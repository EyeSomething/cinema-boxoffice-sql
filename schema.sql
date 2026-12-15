-- Starlight Cinemas Box Office & Seat Occupancy Schema
-- Dialect: SQLite (ANSI SQL compatible)

DROP TABLE IF EXISTS ticket_sales;
DROP TABLE IF EXISTS screenings;
DROP TABLE IF EXISTS theaters;
DROP TABLE IF EXISTS movies;

CREATE TABLE movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    genre TEXT NOT NULL,
    runtime_min INTEGER NOT NULL,
    rating TEXT NOT NULL
);

CREATE TABLE theaters (
    theater_id INTEGER PRIMARY KEY,
    theater_name TEXT NOT NULL,
    format TEXT NOT NULL CHECK (format IN ('Standard', 'IMAX', 'Dolby')),
    seat_capacity INTEGER NOT NULL
);

CREATE TABLE screenings (
    screening_id INTEGER PRIMARY KEY,
    movie_id INTEGER NOT NULL,
    theater_id INTEGER NOT NULL,
    show_date DATE NOT NULL,
    showtime_slot TEXT NOT NULL CHECK (showtime_slot IN ('Matinee', 'Evening', 'Late Night')),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (theater_id) REFERENCES theaters(theater_id)
);

CREATE TABLE ticket_sales (
    sale_id INTEGER PRIMARY KEY,
    screening_id INTEGER NOT NULL,
    tickets_sold INTEGER NOT NULL CHECK (tickets_sold > 0),
    ticket_price REAL NOT NULL,
    concession_spend REAL NOT NULL,
    FOREIGN KEY (screening_id) REFERENCES screenings(screening_id)
);

CREATE INDEX idx_screenings_movie ON screenings(movie_id);
CREATE INDEX idx_sales_screening ON ticket_sales(screening_id);
