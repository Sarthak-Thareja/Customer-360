-- analytics.sql
USE customer_360;

-- =========================================================
-- 1. 30-Day Churn Analysis
-- Identify users who haven't purchased in the last 30 days
-- =========================================================
SELECT 
    u.user_id,
    u.first_name,
    u.last_name,
    u.email,
    MAX(o.order_date) AS last_purchase_date,
    DATEDIFF(CURRENT_DATE, MAX(o.order_date)) AS days_since_last_purchase
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
GROUP BY u.user_id, u.first_name, u.last_name, u.email
HAVING days_since_last_purchase >= 30 OR last_purchase_date IS NULL
ORDER BY days_since_last_purchase DESC;

-- =========================================================
-- 2. Customer Lifetime Value (LTV)
-- Rank users by total revenue generated
-- =========================================================
WITH UserLTV AS (
    SELECT 
        u.user_id,
        u.first_name,
        u.last_name,
        SUM(o.total_amount) AS total_revenue,
        COUNT(o.order_id) AS total_orders
    FROM users u
    JOIN orders o ON u.user_id = o.user_id
    WHERE o.status = 'delivered'
    GROUP BY u.user_id, u.first_name, u.last_name
)
SELECT 
    user_id,
    first_name,
    last_name,
    total_revenue,
    total_orders,
    RANK() OVER(ORDER BY total_revenue DESC) AS ltv_rank
FROM UserLTV
ORDER BY ltv_rank;

-- =========================================================
-- 3. RFM (Recency, Frequency, Monetary) Segmentation
-- =========================================================
WITH RFM_Base AS (
    SELECT 
        user_id,
        DATEDIFF(CURRENT_DATE, MAX(order_date)) AS recency,
        COUNT(order_id) AS frequency,
        SUM(total_amount) AS monetary
    FROM orders
    WHERE status != 'cancelled'
    GROUP BY user_id
)
SELECT 
    user_id,
    recency,
    frequency,
    monetary,
    CASE 
        WHEN recency <= 30 AND frequency >= 10 THEN 'Champions'
        WHEN recency <= 30 AND frequency < 10 THEN 'New / Potential'
        WHEN recency > 30 AND recency <= 60 AND frequency >= 5 THEN 'Need Attention'
        WHEN recency > 60 THEN 'At Risk / Churned'
        ELSE 'Regular'
    END AS customer_segment
FROM RFM_Base;

-- =========================================================
-- 4. Monthly Revenue Growth (MoM)
-- =========================================================
WITH MonthlyRevenue AS (
    SELECT 
        DATE_FORMAT(order_date, '%Y-%m') AS order_month,
        SUM(total_amount) AS current_month_revenue
    FROM orders
    WHERE status != 'cancelled'
    GROUP BY order_month
)
SELECT 
    order_month,
    current_month_revenue,
    LAG(current_month_revenue) OVER(ORDER BY order_month) AS previous_month_revenue,
    ROUND(
        ((current_month_revenue - LAG(current_month_revenue) OVER(ORDER BY order_month)) 
        / LAG(current_month_revenue) OVER(ORDER BY order_month)) * 100, 
    2) AS mom_growth_percentage
FROM MonthlyRevenue;

-- =========================================================
-- 5. Product Affinity (Frequently bought together)
-- =========================================================
SELECT 
    p1.name AS product_A,
    p2.name AS product_B,
    COUNT(*) AS times_bought_together
FROM order_items oi1
JOIN order_items oi2 
    ON oi1.order_id = oi2.order_id 
    AND oi1.product_id < oi2.product_id -- Prevent duplicates (A,B) and (B,A) and self-joins
JOIN products p1 ON oi1.product_id = p1.product_id
JOIN products p2 ON oi2.product_id = p2.product_id
GROUP BY p1.name, p2.name
ORDER BY times_bought_together DESC
LIMIT 10;

-- =========================================================
-- 6. Execution & Validation (EXPLAIN ANALYZE)
-- Demonstrating query plan on the Product Affinity joint query
-- =========================================================
EXPLAIN ANALYZE
SELECT 
    p1.name AS product_A,
    p2.name AS product_B,
    COUNT(*) AS times_bought_together
FROM order_items oi1
JOIN order_items oi2 
    ON oi1.order_id = oi2.order_id 
    AND oi1.product_id < oi2.product_id
JOIN products p1 ON oi1.product_id = p1.product_id
JOIN products p2 ON oi2.product_id = p2.product_id
GROUP BY p1.name, p2.name
ORDER BY times_bought_together DESC
LIMIT 10;

-- =========================================================
-- Cleanup Script (Run gently!)
-- =========================================================
-- DROP DATABASE IF EXISTS customer_360;
