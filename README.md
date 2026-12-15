# Movie Theater Box Office & Seat Occupancy (SQL Case Study)

**Level:** Beginner SQL  
**Tools:** SQLite (ANSI SQL), Python (data build & runner)  
**Dataset:** 2,160 screenings across 4 auditoriums, 8 movies, and 171,435 tickets sold at **Starlight Cinemas** (H1 2025)

---

## Executive Summary

**Starlight Cinemas** generated **\$3.85M in total revenue** (\$2.77M box office + \$1.07M concessions) across **2,160 screenings** in H1 2025. **IMAX** is the standout revenue engine: with just **540 screenings** (half the volume of Standard), IMAX earned **\$1,195,446.00** in box office revenue (**62.7% occupancy** at **\$19.50** avg ticket) compared to **\$823,948.50** across 1,080 Standard screenings (**54.8% occupancy**).

Concession analytics revealed a strong family-audience effect: **Animation** movies (*Paws in Paris*, *Cloud Kingdom*) generate **\$7.85 in concessions per ticket** — **37% higher** than Action, Sci-Fi, or Drama (~\$5.70/ticket).

---

## Database Schema (ERD)

```mermaid
erDiagram
    movies ||--o{ screenings : "shown_in"
    theaters ||--o{ screenings : "hosts"
    screenings ||--|| ticket_sales : "generates"

    movies {
        int movie_id PK
        text title
        text genre
        int runtime_min
        text rating
    }
    theaters {
        int theater_id PK
        text theater_name
        text format
        int seat_capacity
    }
    screenings {
        int screening_id PK
        int movie_id FK
        int theater_id FK
        date show_date
        text showtime_slot
    }
    ticket_sales {
        int sale_id PK
        int screening_id FK
        int tickets_sold
        real ticket_price
        real concession_spend
    }
```

---

## SQL Skills Demonstrated

- Multi-table `INNER JOIN`s (`movies` → `screenings` → `theaters` → `ticket_sales`)
- Arithmetic KPI calculations (`seat_occupancy_pct`, `concession_per_ticket`, combined revenue)
- `CASE WHEN` + `STRFTIME('%w', ...)` for weekend vs. weekday box office splits
- `GROUP BY`, `ORDER BY`, `SUM`, `AVG`, and `ROUND`

---

## Key Findings

### 1. Total Revenue by Movie (Tickets + Concessions)
![Revenue by Movie](visuals/revenue_by_movie.svg)

### 2. Format & Showtime Occupancy Performance

| Format | Screenings | Total Tickets | Avg Ticket Price | Seat Occupancy | Box Office Revenue |
|---|---:|---:|---:|---:|---:|
| IMAX | 540 | 60,906 | \$19.50 | **62.7%** | **\$1,195,446.00** |
| Standard | 1,080 | 65,151 | \$12.50 | 54.8% | \$823,948.50 |
| Dolby | 540 | 45,378 | \$16.50 | 60.0% | \$755,070.00 |

- **Evening shows dominate:** **81.8% seat occupancy** (\$1.35M box office), compared to **50.7%** for Matinees and **43.9%** for Late Night.
- **Weekend surge:** Fri–Sun screenings average **67.3% occupancy** vs. **52.3%** Mon–Thu.

---

## Featured SQL Query

```sql
-- Seat occupancy and box office revenue by theater format
SELECT
    th.format,
    COUNT(DISTINCT sc.screening_id) AS screenings,
    SUM(ts.tickets_sold) AS total_tickets,
    ROUND(AVG(ts.ticket_price), 2) AS avg_ticket_price,
    ROUND(100.0 * SUM(ts.tickets_sold) / SUM(th.seat_capacity), 1) AS seat_occupancy_pct,
    ROUND(SUM(ts.tickets_sold * ts.ticket_price), 2) AS box_office_revenue
FROM theaters th
INNER JOIN screenings sc ON th.theater_id = sc.theater_id
INNER JOIN ticket_sales ts ON sc.screening_id = ts.screening_id
GROUP BY th.format
ORDER BY box_office_revenue DESC;
```

---

## Business Recommendations

1. **Prioritize High-Demand Action/Sci-Fi Releases in IMAX & Dolby Evening Slots:** Evening occupancy hits 81.8% overall and premium formats command a \$4–\$7 price premium with higher fill rates.
2. **Market Family Snack Bundles Around Animation Screenings:** Animation leads concession spend at **\$7.85/ticket**; pre-sold "Kids Combo" online add-ons can lift matinee margins further.
3. **Run Weekday Late-Night Discount Promotions:** Late-night screenings average **43.9% occupancy** — targeted student/loyalty pricing can fill empty seats and capture high-margin popcorn/drink spend.

---

## How to Run Locally

```bash
python scripts/build_and_run.py
```
