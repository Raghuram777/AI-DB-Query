-- Sample SQL Queries for Testing
-- AI Database Query Optimizer

-- ============================================
-- SIMPLE QUERIES
-- ============================================

-- Simple SELECT with WHERE
SELECT * FROM users WHERE email = 'john.doe@example.com';

-- Simple SELECT with specific columns
SELECT id, name, email FROM users WHERE city = 'New York';

-- SELECT with ORDER BY
SELECT name, age FROM users WHERE age > 30 ORDER BY age DESC;

-- ============================================
-- QUERIES WITH ANTI-PATTERNS
-- ============================================

-- Anti-Pattern: SELECT *
SELECT * FROM users;

-- Anti-Pattern: Missing WHERE clause (full table scan)
SELECT id, name, email FROM users;

-- Anti-Pattern: Function in WHERE clause
SELECT * FROM users WHERE UPPER(email) = 'JOHN.DOE@EXAMPLE.COM';

-- Anti-Pattern: LIKE with leading wildcard
SELECT * FROM products WHERE name LIKE '%Laptop%';

-- Anti-Pattern: OR condition
SELECT * FROM orders WHERE status = 'pending' OR status = 'processing';

-- ============================================
-- JOIN QUERIES
-- ============================================

-- Simple INNER JOIN
SELECT u.name, o.total 
FROM users u 
JOIN orders o ON u.id = o.user_id 
WHERE o.status = 'completed';

-- Multiple JOINs
SELECT u.name, o.total, p.name AS product_name, oi.quantity
FROM users u
JOIN orders o ON u.id = o.user_id
JOIN order_items oi ON o.id = oi.order_id
JOIN products p ON oi.product_id = p.id
WHERE u.city = 'New York';

-- LEFT JOIN
SELECT u.name, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name;

-- ============================================
-- QUERIES WITH SUBQUERIES
-- ============================================

-- Subquery in SELECT
SELECT u.name, 
       (SELECT COUNT(*) FROM orders WHERE user_id = u.id) AS order_count
FROM users u
WHERE u.created_at > '2024-01-01';

-- Subquery in WHERE
SELECT * FROM users 
WHERE id IN (SELECT user_id FROM orders WHERE total > 500);

-- Correlated subquery
SELECT u.name, u.email
FROM users u
WHERE EXISTS (
    SELECT 1 FROM orders o 
    WHERE o.user_id = u.id AND o.status = 'completed'
);

-- ============================================
-- AGGREGATE QUERIES
-- ============================================

-- Simple aggregation
SELECT COUNT(*) AS total_users, AVG(age) AS average_age
FROM users;

-- GROUP BY
SELECT city, COUNT(*) AS user_count, AVG(age) AS avg_age
FROM users
GROUP BY city
ORDER BY user_count DESC;

-- HAVING clause
SELECT city, COUNT(*) AS user_count
FROM users
GROUP BY city
HAVING COUNT(*) > 50
ORDER BY user_count DESC;

-- ============================================
-- QUERIES FOR OPTIMIZATION TESTING
-- ============================================

-- Query that could benefit from index on 'age'
SELECT * FROM users WHERE age > 25 AND age < 35;

-- Query that needs compound index
SELECT * FROM users WHERE city = 'New York' AND age > 30;

-- Query with ORDER BY that could use index
SELECT * FROM orders WHERE status = 'completed' ORDER BY order_date DESC LIMIT 10;

-- Query with JOIN that could benefit from indexes
SELECT u.name, COUNT(o.id) AS order_count, SUM(o.total) AS total_spent
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE o.order_date > CURRENT_DATE - INTERVAL '30 days'
GROUP BY u.id, u.name
ORDER BY total_spent DESC
LIMIT 20;

-- Complex query with multiple optimization opportunities
SELECT 
    u.name,
    u.city,
    COUNT(DISTINCT o.id) AS order_count,
    SUM(o.total) AS total_spent,
    AVG(o.total) AS avg_order_value,
    COUNT(DISTINCT oi.product_id) AS unique_products
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
LEFT JOIN order_items oi ON o.id = oi.order_id
WHERE u.created_at > '2023-01-01'
GROUP BY u.id, u.name, u.city
HAVING COUNT(DISTINCT o.id) > 5
ORDER BY total_spent DESC
LIMIT 50;

-- ============================================
-- QUERIES THAT SHOULD PERFORM WELL
-- ============================================

-- Using existing index on email
SELECT id, name FROM users WHERE email = 'user100@example.com';

-- Using existing index on city
SELECT COUNT(*) FROM users WHERE city = 'New York';

-- Using existing index on status
SELECT * FROM orders WHERE status = 'completed' LIMIT 100;

-- Efficient JOIN using indexed foreign key
SELECT u.name, o.total
FROM orders o
JOIN users u ON o.user_id = u.id
WHERE o.id = 1000;
