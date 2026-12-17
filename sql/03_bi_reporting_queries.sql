SELECT movie_id, title, genre, duration_min 
FROM movies 
WHERE rating = 'A';

-- 2. Active Customer List by Date (Operación iv: Clientes con boletos el 2026-11-06)
SELECT DISTINCT c.customer_id, c.full_name, c.email
FROM customers c
JOIN tickets t ON c.customer_id = t.customer_id
JOIN showtimes s ON t.showtime_id = s.showtime_id
WHERE s.show_date = '2026-11-06';

-- 3. Screen Utilization & Showtime Volume (Operación v: Funciones por sala)
SELECT sc.screen_id, sc.name AS screen_name, sc.capacity, COUNT(sh.showtime_id) AS total_showtimes
FROM screens sc
LEFT JOIN showtimes sh ON sc.screen_id = sh.screen_id
GROUP BY sc.screen_id, sc.name, sc.capacity;

-- 4. Specific Showtime Sales Audit (Operación vi: Boletos vendidos 2026-11-07 20:00)
SELECT t.ticket_id, c.full_name AS customer, m.title AS movie, s.show_date, s.show_time, t.seat, s.price_mxn
FROM tickets t
JOIN customers c ON t.customer_id = c.customer_id
JOIN showtimes s ON t.showtime_id = s.showtime_id
JOIN movies m ON s.movie_id = m.movie_id
WHERE s.show_date = '2026-11-07' 
  AND s.show_time = '20:00:00' 
  AND t.status = 'Vendido';

-- 5. BONUS KPI para tu portafolio: Ingresos reales y % de ocupación por función
SELECT 
    s.showtime_id,
    m.title AS movie,
    sc.name AS screen,
    sc.capacity,
    COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) AS tickets_sold,
    ROUND((COUNT(CASE WHEN t.status = 'Vendido' THEN 1 END) / sc.capacity) * 100, 2) AS occupancy_rate_pct,
    SUM(CASE WHEN t.status = 'Vendido' THEN s.price_mxn ELSE 0 END) AS total_revenue_mxn
FROM showtimes s
JOIN movies m ON s.movie_id = m.movie_id
JOIN screens sc ON s.screen_id = sc.screen_id
LEFT JOIN tickets t ON s.showtime_id = t.showtime_id
GROUP BY s.showtime_id, m.title, sc.name, sc.capacity;
