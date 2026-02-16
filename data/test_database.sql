-- Sample Database Schema for Testing
-- AI Database Query Optimizer

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    age INTEGER,
    city VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create orders table
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    total DECIMAL(10, 2) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create products table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(100),
    stock INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create order_items table
CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    price DECIMAL(10, 2) NOT NULL
);

-- Insert sample data into users
INSERT INTO users (name, email, age, city) VALUES
('John Doe', 'john.doe@example.com', 30, 'New York'),
('Jane Smith', 'jane.smith@example.com', 25, 'Los Angeles'),
('Bob Johnson', 'bob.johnson@example.com', 35, 'Chicago'),
('Alice Williams', 'alice.williams@example.com', 28, 'Houston'),
('Charlie Brown', 'charlie.brown@example.com', 32, 'Phoenix'),
('Diana Prince', 'diana.prince@example.com', 29, 'Philadelphia'),
('Ethan Hunt', 'ethan.hunt@example.com', 40, 'San Antonio'),
('Fiona Apple', 'fiona.apple@example.com', 27, 'San Diego'),
('George Martin', 'george.martin@example.com', 45, 'Dallas'),
('Helen Troy', 'helen.troy@example.com', 33, 'San Jose');

-- Generate more users for testing large datasets
INSERT INTO users (name, email, age, city)
SELECT 
    'User ' || generate_series AS name,
    'user' || generate_series || '@example.com' AS email,
    20 + (random() * 50)::INTEGER AS age,
    (ARRAY['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'])[floor(random() * 5 + 1)] AS city
FROM generate_series(11, 1000);

-- Insert sample products
INSERT INTO products (name, description, price, category, stock) VALUES
('Laptop', 'High-performance laptop', 1299.99, 'Electronics', 50),
('Smartphone', 'Latest smartphone model', 899.99, 'Electronics', 100),
('Headphones', 'Noise-canceling headphones', 199.99, 'Electronics', 75),
('Book', 'Bestselling novel', 19.99, 'Books', 200),
('Coffee Maker', 'Automatic coffee maker', 89.99, 'Home', 30),
('Desk Chair', 'Ergonomic office chair', 249.99, 'Furniture', 25),
('Monitor', '27-inch 4K monitor', 399.99, 'Electronics', 40),
('Keyboard', 'Mechanical keyboard', 129.99, 'Electronics', 60),
('Mouse', 'Wireless mouse', 49.99, 'Electronics', 80),
('Tablet', '10-inch tablet', 499.99, 'Electronics', 45);

-- Generate more products
INSERT INTO products (name, description, price, category, stock)
SELECT 
    'Product ' || generate_series AS name,
    'Description for product ' || generate_series AS description,
    (random() * 1000 + 10)::DECIMAL(10,2) AS price,
    (ARRAY['Electronics', 'Books', 'Home', 'Furniture', 'Sports'])[floor(random() * 5 + 1)] AS category,
    (random() * 100)::INTEGER AS stock
FROM generate_series(11, 500);

-- Insert sample orders
INSERT INTO orders (user_id, total, status)
SELECT 
    (random() * 999 + 1)::INTEGER AS user_id,
    (random() * 1000 + 50)::DECIMAL(10,2) AS total,
    (ARRAY['pending', 'processing', 'shipped', 'delivered', 'completed'])[floor(random() * 5 + 1)] AS status
FROM generate_series(1, 5000);

-- Insert order items
INSERT INTO order_items (order_id, product_id, quantity, price)
SELECT 
    o.id AS order_id,
    (random() * 499 + 1)::INTEGER AS product_id,
    (random() * 5 + 1)::INTEGER AS quantity,
    (random() * 500 + 10)::DECIMAL(10,2) AS price
FROM orders o
CROSS JOIN generate_series(1, 2);

-- Create some indexes for testing
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_city ON users(city);
CREATE INDEX IF NOT EXISTS idx_orders_user_id ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);

-- Update statistics
ANALYZE users;
ANALYZE orders;
ANALYZE products;
ANALYZE order_items;

-- Display table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
    n_live_tup AS row_count
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

COMMIT;
