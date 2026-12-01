CREATE DATABASE support_api
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;


USE support_api;


CREATE TABLE customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    subject VARCHAR(120) NOT NULL,
    priority ENUM('low', 'medium', 'high') DEFAULT 'medium',
    status ENUM('open', 'in_progress', 'resolved') DEFAULT 'open',

    FOREIGN KEY (customer_id) REFERENCES customers(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


INSERT INTO customers (name, email) VALUES
('Ananya Rao', 'ananya@example.com'),
('Ravi Kumar', 'ravi@example.com'),
('Meera Shah', 'meera@example.com');


INSERT INTO tickets (customer_id, subject, priority, status) VALUES
(1, 'Unable to log in', 'high', 'open'),
(2, 'Invoice download fails', 'medium', 'in_progress'),
(3, 'Update contact details', 'low', 'resolved');
