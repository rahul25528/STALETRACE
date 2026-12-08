USE staletrace_db;

CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    stock_quantity INT NOT NULL DEFAULT 0,
    version INT NOT NULL DEFAULT 1,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

INSERT INTO products
    (product_name, price, stock_quantity)
VALUES
    ('Smartphone', 50000.00, 100),
    ('Laptop', 75000.00, 50),
    ('Headphones', 2500.00, 200),
    ('Smartwatch', 15000.00, 80),
    ('Keyboard', 3500.00, 120);