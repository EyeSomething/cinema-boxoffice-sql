"""Build Starlight Cinemas SQLite DB, run SQL queries, and generate SVG visuals."""

from __future__ import annotations

import csv
import datetime as dt
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CSV_DIR = DATA_DIR / "csv"
DB_PATH = DATA_DIR / "cinema.db"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"
VISUALS_DIR = ROOT / "visuals"


def ensure_dirs() -> None:
    for d in (DATA_DIR, CSV_DIR, RESULTS_DIR, VISUALS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def generate_data():
    rng = random.Random(404)
    movies = [
        (1, "Solaris Horizon", "Sci-Fi", 142, "PG-13"),
        (2, "Velocity Strike", "Action", 128, "PG-13"),
        (3, "Paws in Paris", "Animation", 96, "PG"),
        (4, "The Last Violin", "Drama", 118, "PG-13"),
        (5, "Midnight Hollow", "Horror", 104, "R"),
        (6, "Laugh Track", "Comedy", 102, "PG-13"),
        (7, "Iron Odyssey", "Action", 136, "PG-13"),
        (8, "Cloud Kingdom", "Animation", 98, "G"),
    ]
    theaters = [
        (1, "Hall 1", "Standard", 120),
        (2, "Hall 2", "Standard", 100),
        (3, "Hall 3", "Dolby", 140),
        (4, "IMAX Grand", "IMAX", 180),
    ]
    theater_map = {t[0]: t for t in theaters}
    movie_weights = [18, 17, 15, 10, 11, 9, 14, 12]
    slots = ["Matinee", "Evening", "Late Night"]

    screenings = []
    sales = []
    sc_id = 1
    start = dt.date(2025, 1, 1)

    for day in range(180):  # 6 months of daily screenings
        sdate = start + dt.timedelta(days=day)
        is_wknd = sdate.weekday() in (4, 5, 6)
        for th in theaters:
            for slot in slots:
                movie = rng.choices(movies, weights=movie_weights, k=1)[0]
                screenings.append((sc_id, movie[0], th[0], sdate.isoformat(), slot))

                # Occupancy driven by slot, weekend, format, and movie popularity
                occ = {"Matinee": 0.40, "Evening": 0.72, "Late Night": 0.34}[slot]
                if is_wknd:
                    occ += 0.16
                if th[2] == "IMAX":
                    occ += 0.08
                elif th[2] == "Dolby":
                    occ += 0.05
                occ = max(0.12, min(0.98, rng.gauss(occ, 0.09)))
                tickets = max(8, int(th[3] * occ))

                base_price = {"Standard": 13.50, "Dolby": 17.50, "IMAX": 20.50}[th[2]]
                if slot == "Matinee":
                    base_price -= 3.00
                concession_per_tkt = 7.80 if movie[2] == "Animation" else (6.40 if slot == "Evening" else 5.20)
                concession = round(tickets * rng.gauss(concession_per_tkt, 0.8), 2)
                sales.append((sc_id, sc_id, tickets, round(base_price, 2), max(0.0, concession)))
                sc_id += 1

    return movies, theaters, screenings, sales


def write_csv(path: Path, headers: list[str], rows: list[tuple]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def build_database(movies, theaters, screenings, sales) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO movies VALUES (?, ?, ?, ?, ?)", movies)
    conn.executemany("INSERT INTO theaters VALUES (?, ?, ?, ?)", theaters)
    conn.executemany("INSERT INTO screenings VALUES (?, ?, ?, ?, ?)", screenings)
    conn.executemany("INSERT INTO ticket_sales VALUES (?, ?, ?, ?, ?)", sales)
    conn.commit()
    conn.close()

    write_csv(CSV_DIR / "movies.csv", ["movie_id", "title", "genre", "runtime_min", "rating"], movies)
    write_csv(CSV_DIR / "theaters.csv", ["theater_id", "theater_name", "format", "seat_capacity"], theaters)
    write_csv(CSV_DIR / "screenings.csv", ["screening_id", "movie_id", "theater_id", "show_date", "showtime_slot"], screenings)
    write_csv(CSV_DIR / "ticket_sales.csv", ["sale_id", "screening_id", "tickets_sold", "ticket_price", "concession_spend"], sales)


def split_sql(sql_text: str) -> list[str]:
    stmts, buf = [], []
    for line in sql_text.splitlines():
        s = line.strip()
        if not s or s.startswith("--"):
            continue
        buf.append(line)
        if s.endswith(";"):
            stmts.append("\n".join(buf))
            buf = []
    if buf:
        stmts.append("\n".join(buf))
    return stmts


def run_queries():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    outputs = {}
    for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
        for idx, stmt in enumerate(split_sql(sql_file.read_text(encoding="utf-8")), start=1):
            cur.execute(stmt)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            key = f"{sql_file.stem}_q{idx}"
            outputs[key] = (cols, rows)
            write_csv(RESULTS_DIR / f"{key}.csv", cols, rows)
    conn.close()
    return outputs


def make_hbar_svg(title: str, subtitle: str, labels: list[str], vals: list[float], color: str, out_path: Path) -> None:
    width, height = 820, 400
    pad_l, pad_r, pad_t, pad_b = 155, 95, 74, 38
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b
    max_val = max(vals) * 1.15
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0f172a" rx="12"/>',
        f'<text x="36" y="34" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700">{title}</text>',
        f'<text x="36" y="54" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">{subtitle}</text>',
    ]
    step = plot_h / len(labels)
    bar_h = min(30, step * 0.62)
    for i, (lbl, val) in enumerate(zip(labels, vals)):
        y = pad_t + i * step + (step - bar_h) / 2
        w = plot_w * val / max_val
        lines.append(f'<text x="{pad_l - 12}" y="{y + bar_h/2 + 4:.1f}" text-anchor="end" fill="#e2e8f0" font-family="Segoe UI, Arial, sans-serif" font-size="12">{lbl}</text>')
        lines.append(f'<rect x="{pad_l}" y="{y:.1f}" width="{w:.1f}" height="{bar_h:.1f}" rx="5" fill="{color}"/>')
        lines.append(f'<text x="{pad_l + w + 8:.1f}" y="{y + bar_h/2 + 4:.1f}" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="600">${val/1000:.0f}k</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    build_database(*generate_data())
    outputs = run_queries()
    _, m_rows = outputs["01_boxoffice_by_movie_q1"]
    make_hbar_svg("Total Revenue by Movie (Tickets + Concessions)", "Starlight Cinemas — H1 2025 (2,160 Screenings)", [r[0] for r in m_rows], [float(r[6]) for r in m_rows], "#a78bfa", VISUALS_DIR / "revenue_by_movie.svg")
    for k, (cols, rows) in outputs.items():
        print(f"\n--- {k} ---")
        print(" | ".join(cols))
        for r in rows[:8]:
            print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()
