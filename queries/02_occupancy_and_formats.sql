-- ============================================================
-- 02. Seat Occupancy, Format Lift & Weekend vs. Weekday Demand
-- Skills: JOIN, Arithmetic Ratios, CASE WHEN, STRFTIME, GROUP BY
-- ============================================================

-- 2.1 Seat occupancy and revenue by showtime slot
SELECT
    sc.showtime_slot,
    COUNT(DISTINCT sc.screening_id) AS total_screenings,
    SUM(ts.tickets_sold) AS tickets_sold,
    SUM(th.seat_capacity) AS total_seats_available,
    ROUND(100.0 * SUM(ts.tickets_sold) / SUM(th.seat_capacity), 1) AS seat_occupancy_pct,
    ROUND(SUM(ts.tickets_sold * ts.ticket_price), 2) AS box_office_revenue
FROM screenings sc
INNER JOIN theaters th ON sc.theater_id = th.theater_id
INNER JOIN ticket_sales ts ON sc.screening_id = ts.screening_id
GROUP BY sc.showtime_slot
ORDER BY seat_occupancy_pct DESC;

-- 2.2 Theater format performance (IMAX vs. Dolby vs. Standard)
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

-- 2.3 Weekend vs. Weekday box office comparison
SELECT
    CASE
        WHEN CAST(STRFTIME('%w', sc.show_date) AS INTEGER) IN (0, 5, 6) THEN 'Weekend (Fri-Sun)'
        ELSE 'Weekday (Mon-Thu)'
    END AS day_type,
    COUNT(DISTINCT sc.screening_id) AS screenings,
    SUM(ts.tickets_sold) AS total_tickets,
    ROUND(100.0 * SUM(ts.tickets_sold) / SUM(th.seat_capacity), 1) AS seat_occupancy_pct,
    ROUND(SUM(ts.tickets_sold * ts.ticket_price + ts.concession_spend), 2) AS total_revenue
FROM screenings sc
INNER JOIN theaters th ON sc.theater_id = th.theater_id
INNER JOIN ticket_sales ts ON sc.screening_id = ts.screening_id
GROUP BY day_type
ORDER BY total_revenue DESC;
