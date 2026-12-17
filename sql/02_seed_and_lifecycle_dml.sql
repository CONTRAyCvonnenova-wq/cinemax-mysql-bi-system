INSERT INTO movies (movie_id, title, genre, duration_min, rating) VALUES
('P01', 'Horizonte Azul', 'Aventura', 110, 'A'),
('P02', 'Código Oculto', 'Suspenso', 105, 'B'),
('P03', 'Viaje Estelar', 'Ciencia ficción', 125, 'A'),
('P04', 'La Última Nota', 'Drama', 98, 'B');

INSERT INTO screens (screen_id, name, capacity, screen_type) VALUES
('S01', 'Sala Norte', 80, 'Tradicional'),
('S02', 'Sala Sur', 60, '3D'),
('S03', 'Sala Central', 100, 'Tradicional');

INSERT INTO showtimes (showtime_id, movie_id, screen_id, show_date, show_time, price_mxn) VALUES
('F01', 'P01', 'S01', '2026-11-06', '16:00:00', 90.00),
('F02', 'P02', 'S02', '2026-11-06', '19:00:00', 120.00),
('F03', 'P03', 'S03', '2026-11-07', '18:00:00', 110.00),
('F04', 'P04', 'S01', '2026-11-07', '20:00:00', 85.00);

INSERT INTO customers (customer_id, full_name, email, phone) VALUES
('C01', 'Ana Torres', 'ana.torres@ejemplo.com', '8441001001'),
('C02', 'Luis Pérez', 'luis.perez@ejemplo.com', '8441001002'),
('C03', 'Marta Ríos', 'marta.rios@ejemplo.com', '8441001003');

INSERT INTO tickets (ticket_id, showtime_id, customer_id, seat, status) VALUES
('B01', 'F01', 'C01', 'A01', 'Vendido'),
('B02', 'F02', 'C02', 'B05', 'Reservado'),
('B03', 'F03', 'C03', 'C08', 'Vendido'),
('B04', 'F04', 'C01', 'D02', 'Cancelado');

-- Lifecycle Management (Operación ii: Actualizar correo)
UPDATE customers 
SET email = 'martha.rios.soberanis@ejemplo.com' 
WHERE customer_id = 'C03';

-- Safe Deletion (Operación vii: Eliminar registro hijo sin romper integridad)
-- Nota: B03 es tabla hija, por lo que puede eliminarse directamente.
DELETE FROM tickets WHERE ticket_id = 'B03';

-- Referential Integrity Demonstration (Operación viii)
-- Nota para portafolio: Para eliminar la tabla padre 'showtimes', primero se debe 
-- eliminar la restricción FK o la tabla dependiente 'tickets' para evitar errores de integridad.
-- ALTER TABLE tickets DROP FOREIGN KEY fk_ticket_showtime;
-- DROP TABLE showtimes;
