CREATE DATABASE IF NOT EXISTS cinemax_ops;
USE cinemax_ops;

-- 1. Movies Table
CREATE TABLE movies (
    movie_id VARCHAR(10) PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    genre VARCHAR(50) NOT NULL,
    duration_min INT NOT NULL,
    rating VARCHAR(10) NOT NULL
);

-- 2. Screening Rooms (Screens) Table
CREATE TABLE screens (
    screen_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    capacity INT NOT NULL,
    screen_type VARCHAR(30) NOT NULL
);

-- 3. Showtimes Table
CREATE TABLE showtimes (
    showtime_id VARCHAR(10) PRIMARY KEY,
    movie_id VARCHAR(10) NOT NULL,
    screen_id VARCHAR(10) NOT NULL,
    show_date DATE NOT NULL,
    show_time TIME NOT NULL,
    price_mxn DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_showtime_movie FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    CONSTRAINT fk_showtime_screen FOREIGN KEY (screen_id) REFERENCES screens(screen_id)
);

-- 4. Customers Table
CREATE TABLE customers (
    customer_id VARCHAR(10) PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20) NOT NULL
);

-- 5. Tickets Table
CREATE TABLE tickets (
    ticket_id VARCHAR(10) PRIMARY KEY,
    showtime_id VARCHAR(10) NOT NULL,
    customer_id VARCHAR(10) NOT NULL,
    seat VARCHAR(10) NOT NULL,
    status ENUM('Vendido', 'Reservado', 'Cancelado') NOT NULL,
    CONSTRAINT fk_ticket_showtime FOREIGN KEY (showtime_id) REFERENCES showtimes(showtime_id),
    CONSTRAINT fk_ticket_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Schema Evolution (Operación i: Agregar sinopsis)
ALTER TABLE movies ADD COLUMN synopsis VARCHAR(200);
