-- ============================================================
-- 01. Box Office & Concessions Performance by Movie and Genre
-- Skills: INNER JOIN, SUM, AVG, ROUND, GROUP BY, ORDER BY
-- ============================================================

-- 1.1 Top movies by total ticket + concession revenue
SELECT
    m.title,
    m.genre,
    COUNT(DISTINCT sc.screening_id) AS screenings_count,
    SUM(ts.tickets_sold) AS total_tickets,
    ROUND(SUM(ts.tickets_sold * ts.ticket_price), 2) AS box_office_revenue,
    ROUND(SUM(ts.concession_spend), 2) AS concession_revenue,
    ROUND(SUM(ts.tickets_sold * ts.ticket_price + ts.concession_spend), 2) AS total_revenue
FROM movies m
INNER JOIN screenings sc ON m.movie_id = sc.movie_id
INNER JOIN ticket_sales ts ON sc.screening_id = ts.screening_id
GROUP BY m.movie_id, m.title, m.genre
ORDER BY total_revenue DESC;

-- 1.2 Revenue and average concession spend per ticket by genre
SELECT
    m.genre,
    SUM(ts.tickets_sold) AS total_tickets,
    ROUND(SUM(ts.tickets_sold * ts.ticket_price), 2) AS box_office_revenue,
    ROUND(SUM(ts.concession_spend) / SUM(ts.tickets_sold), 2) AS concession_per_ticket
FROM movies m
INNER JOIN screenings sc ON m.movie_id = sc.movie_id
INNER JOIN ticket_sales ts ON sc.screening_id = ts.screening_id
GROUP BY m.genre
ORDER BY box_office_revenue DESC;
