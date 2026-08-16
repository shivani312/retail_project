-- =============================================================================
-- Retail Sales Analysis — SQL Queries (MySQL / SQL Server compatible syntax
-- noted where they differ)
-- Load superstore_sales_clean.csv into a table named `orders` before running.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- SCHEMA
-- -----------------------------------------------------------------------------
CREATE TABLE orders (
    row_id            INT PRIMARY KEY,
    order_id          VARCHAR(20),
    order_date        DATE,
    ship_date         DATE,
    ship_mode         VARCHAR(30),
    customer_id       VARCHAR(20),
    segment           VARCHAR(30),
    country           VARCHAR(50),
    city              VARCHAR(50),
    state             VARCHAR(50),
    region            VARCHAR(20),
    product_id        VARCHAR(30),
    category          VARCHAR(30),
    sub_category      VARCHAR(30),
    product_name      VARCHAR(150),
    sales             DECIMAL(12,2),
    quantity          INT,
    discount           DECIMAL(4,2),
    profit            DECIMAL(12,2)
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_category ON orders(category, sub_category);

-- =============================================================================
-- SECTION 1: BASIC SELECT / FILTER / SORT
-- =============================================================================

-- 1. All orders from the West region, most recent first
SELECT * FROM orders WHERE region = 'West' ORDER BY order_date DESC;

-- 2. Orders with a discount greater than 30%
SELECT order_id, product_name, discount, profit FROM orders WHERE discount > 0.30;

-- 3. Top 10 highest-sales orders
SELECT order_id, product_name, sales FROM orders ORDER BY sales DESC LIMIT 10;
-- SQL Server equivalent: SELECT TOP 10 order_id, product_name, sales FROM orders ORDER BY sales DESC;

-- 4. Orders shipped later than 5 days after order date
SELECT order_id, order_date, ship_date, DATEDIFF(ship_date, order_date) AS delay_days
FROM orders
WHERE DATEDIFF(ship_date, order_date) > 5;

-- 5. Distinct categories and sub-categories
SELECT DISTINCT category, sub_category FROM orders ORDER BY category, sub_category;

-- =============================================================================
-- SECTION 2: AGGREGATION / GROUP BY / HAVING
-- =============================================================================

-- 6. Total sales and profit by category
SELECT category, SUM(sales) AS total_sales, SUM(profit) AS total_profit
FROM orders GROUP BY category ORDER BY total_sales DESC;

-- 7. Average order value by segment
SELECT segment, ROUND(AVG(sales),2) AS avg_sale_line
FROM orders GROUP BY segment;

-- 8. Sub-categories that are net loss-making overall
SELECT sub_category, SUM(profit) AS total_profit
FROM orders GROUP BY sub_category HAVING SUM(profit) < 0 ORDER BY total_profit;

-- 9. Regions with more than 500 orders
SELECT region, COUNT(DISTINCT order_id) AS order_count
FROM orders GROUP BY region HAVING COUNT(DISTINCT order_id) > 500;

-- 10. Monthly sales totals
SELECT DATE_FORMAT(order_date, '%Y-%m') AS year_month, SUM(sales) AS total_sales
FROM orders GROUP BY year_month ORDER BY year_month;
-- SQL Server: FORMAT(order_date, 'yyyy-MM') AS year_month

-- 11. Customers with total lifetime sales above $10,000
SELECT customer_id, SUM(sales) AS lifetime_sales
FROM orders GROUP BY customer_id
HAVING SUM(sales) > 10000
ORDER BY lifetime_sales DESC;

-- 12. Average discount and profit margin by category
SELECT category,
       ROUND(AVG(discount),3) AS avg_discount,
       ROUND(SUM(profit)/SUM(sales),3) AS profit_margin
FROM orders GROUP BY category;

-- =============================================================================
-- SECTION 3: CASE WHEN / CONDITIONAL LOGIC
-- =============================================================================

-- 13. Classify each order into a profit tier
SELECT order_id, profit,
    CASE
        WHEN profit < 0 THEN 'Loss'
        WHEN profit BETWEEN 0 AND 50 THEN 'Low Profit'
        WHEN profit BETWEEN 50.01 AND 200 THEN 'Medium Profit'
        ELSE 'High Profit'
    END AS profit_tier
FROM orders;

-- 14. Flag high discount orders
SELECT order_id, discount,
    CASE WHEN discount >= 0.4 THEN 'High Discount' ELSE 'Normal Discount' END AS discount_flag
FROM orders;

-- 15. Count of orders per profit tier
SELECT
    CASE
        WHEN profit < 0 THEN 'Loss'
        WHEN profit BETWEEN 0 AND 50 THEN 'Low Profit'
        WHEN profit BETWEEN 50.01 AND 200 THEN 'Medium Profit'
        ELSE 'High Profit'
    END AS profit_tier,
    COUNT(*) AS order_count
FROM orders
GROUP BY profit_tier;

-- =============================================================================
-- SECTION 4: JOINS (self-contained example using a customers summary subquery)
-- =============================================================================

-- 16. INNER JOIN — orders with a customers summary table
-- (Illustrative: this dataset only has customer_id, not a name; assumes a
--  separate `customers` table: customer_id, customer_name, segment)
SELECT o.order_id, o.sales, c.customer_name, c.segment
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id;

-- 17. LEFT JOIN — all customers, even those with zero recent orders
SELECT c.customer_id, c.customer_name, o.order_id
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id;

-- 18. RIGHT JOIN — all orders, even if customer master record is missing
SELECT o.order_id, c.customer_name
FROM customers c
RIGHT JOIN orders o ON c.customer_id = o.customer_id;

-- 19. FULL OUTER JOIN (MySQL emulation via UNION; SQL Server supports FULL JOIN natively)
SELECT c.customer_id, c.customer_name, o.order_id
FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id
UNION
SELECT c.customer_id, c.customer_name, o.order_id
FROM customers c RIGHT JOIN orders o ON c.customer_id = o.customer_id;

-- 20. SELF JOIN — customers who ordered the same product on different dates
SELECT a.customer_id, a.product_id, a.order_date AS first_order, b.order_date AS later_order
FROM orders a
JOIN orders b
  ON a.customer_id = b.customer_id
 AND a.product_id = b.product_id
 AND a.order_date < b.order_date;

-- =============================================================================
-- SECTION 5: UNION
-- =============================================================================

-- 21. Combine high-value Furniture and Technology orders into one list
SELECT order_id, category, sales FROM orders WHERE category = 'Furniture' AND sales > 2000
UNION
SELECT order_id, category, sales FROM orders WHERE category = 'Technology' AND sales > 2000;

-- 22. UNION ALL — every order in Central or South region (keeps duplicates)
SELECT order_id, region FROM orders WHERE region = 'Central'
UNION ALL
SELECT order_id, region FROM orders WHERE region = 'South';

-- =============================================================================
-- SECTION 6: CTEs AND SUBQUERIES
-- =============================================================================

-- 23. CTE: top 5 customers by profit
WITH customer_profit AS (
    SELECT customer_id, customer_name, SUM(profit) AS total_profit
    FROM orders
    GROUP BY customer_id, customer_name
)
SELECT * FROM customer_profit ORDER BY total_profit DESC LIMIT 5;

-- 24. Subquery: orders above the overall average sales
SELECT order_id, sales
FROM orders
WHERE sales > (SELECT AVG(sales) FROM orders);

-- 25. Correlated subquery: each customer's highest single sale
SELECT o1.customer_id, o1.order_id, o1.sales
FROM orders o1
WHERE o1.sales = (SELECT MAX(o2.sales) FROM orders o2 WHERE o2.customer_id = o1.customer_id);

-- 26. CTE chaining: monthly sales -> then flag above-average months
WITH monthly AS (
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS ym, SUM(sales) AS monthly_sales
    FROM orders GROUP BY ym
),
avg_monthly AS (
    SELECT AVG(monthly_sales) AS avg_sales FROM monthly
)
SELECT m.ym, m.monthly_sales,
       CASE WHEN m.monthly_sales > a.avg_sales THEN 'Above Average' ELSE 'Below Average' END AS status
FROM monthly m CROSS JOIN avg_monthly a
ORDER BY m.ym;

-- =============================================================================
-- SECTION 7: WINDOW FUNCTIONS
-- =============================================================================

-- 27. ROW_NUMBER — rank orders within each customer by sales
SELECT customer_id, order_id, sales,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY sales DESC) AS rn
FROM orders;

-- 28. RANK — rank products by total sales within category
SELECT category, product_name, SUM(sales) AS total_sales,
       RANK() OVER (PARTITION BY category ORDER BY SUM(sales) DESC) AS sales_rank
FROM orders
GROUP BY category, product_name;

-- 29. DENSE_RANK — dense rank of states by total profit
SELECT state, SUM(profit) AS total_profit,
       DENSE_RANK() OVER (ORDER BY SUM(profit) DESC) AS profit_rank
FROM orders GROUP BY state;

-- 30. LAG — month-over-month sales comparison
WITH monthly AS (
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS ym, SUM(sales) AS monthly_sales
    FROM orders GROUP BY ym
)
SELECT ym, monthly_sales,
       LAG(monthly_sales) OVER (ORDER BY ym) AS prev_month_sales,
       monthly_sales - LAG(monthly_sales) OVER (ORDER BY ym) AS mom_change
FROM monthly;

-- 31. LEAD — next month's sales alongside current
WITH monthly AS (
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS ym, SUM(sales) AS monthly_sales
    FROM orders GROUP BY ym
)
SELECT ym, monthly_sales,
       LEAD(monthly_sales) OVER (ORDER BY ym) AS next_month_sales
FROM monthly;

-- 32. Running total of sales by date
SELECT order_date, SUM(sales) AS daily_sales,
       SUM(SUM(sales)) OVER (ORDER BY order_date) AS running_total
FROM orders
GROUP BY order_date
ORDER BY order_date;

-- 33. Rolling 3-month average sales
WITH monthly AS (
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS ym, SUM(sales) AS monthly_sales
    FROM orders GROUP BY ym
)
SELECT ym, monthly_sales,
       AVG(monthly_sales) OVER (ORDER BY ym ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS rolling_3mo_avg
FROM monthly;

-- 34. NTILE — split customers into 4 value quartiles
SELECT customer_id, SUM(sales) AS lifetime_sales,
       NTILE(4) OVER (ORDER BY SUM(sales) DESC) AS value_quartile
FROM orders GROUP BY customer_id;

-- 35. PERCENT_RANK — percentile rank of each order's profit
SELECT order_id, profit,
       PERCENT_RANK() OVER (ORDER BY profit) AS profit_percentile
FROM orders;

-- =============================================================================
-- SECTION 8: VIEWS
-- =============================================================================

-- 36. View: monthly KPI summary
CREATE VIEW vw_monthly_kpis AS
SELECT DATE_FORMAT(order_date, '%Y-%m') AS year_month,
       COUNT(DISTINCT order_id) AS total_orders,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit,
       ROUND(SUM(profit)/SUM(sales), 4) AS profit_margin
FROM orders
GROUP BY year_month;

-- 37. View: customer summary
CREATE VIEW vw_customer_summary AS
SELECT customer_id, segment,
       COUNT(DISTINCT order_id) AS order_count,
       SUM(sales) AS lifetime_sales,
       SUM(profit) AS lifetime_profit
FROM orders
GROUP BY customer_id, segment;

-- 38. Query the view
SELECT * FROM vw_monthly_kpis ORDER BY year_month;

-- =============================================================================
-- SECTION 9: MORE BUSINESS-QUESTION QUERIES
-- =============================================================================

-- 39. Top 5 most profitable products
SELECT product_name, SUM(profit) AS total_profit
FROM orders GROUP BY product_name ORDER BY total_profit DESC LIMIT 5;

-- 40. Bottom 5 least profitable products
SELECT product_name, SUM(profit) AS total_profit
FROM orders GROUP BY product_name ORDER BY total_profit ASC LIMIT 5;

-- 41. Year-over-year sales growth
WITH yearly AS (
    SELECT YEAR(order_date) AS yr, SUM(sales) AS total_sales
    FROM orders GROUP BY yr
)
SELECT yr, total_sales,
       LAG(total_sales) OVER (ORDER BY yr) AS prev_year_sales,
       ROUND((total_sales - LAG(total_sales) OVER (ORDER BY yr)) /
             LAG(total_sales) OVER (ORDER BY yr) * 100, 2) AS yoy_growth_pct
FROM yearly;

-- 42. Average shipping delay by ship mode
SELECT ship_mode, ROUND(AVG(DATEDIFF(ship_date, order_date)),2) AS avg_delay_days
FROM orders GROUP BY ship_mode;

-- 43. Orders with the highest discount per category (using window function)
SELECT * FROM (
    SELECT category, order_id, discount,
           RANK() OVER (PARTITION BY category ORDER BY discount DESC) AS rnk
    FROM orders
) ranked
WHERE rnk = 1;

-- 44. Repeat vs one-time customers
SELECT
    CASE WHEN order_count = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
    COUNT(*) AS customer_count
FROM (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM orders GROUP BY customer_id
) t
GROUP BY customer_type;

-- 45. State-level profit margin ranking
SELECT state,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit,
       ROUND(SUM(profit)/SUM(sales),4) AS profit_margin,
       RANK() OVER (ORDER BY SUM(profit)/SUM(sales) DESC) AS margin_rank
FROM orders GROUP BY state;

-- 46. Products never sold at a discount
SELECT DISTINCT product_name FROM orders
WHERE product_name NOT IN (SELECT product_name FROM orders WHERE discount > 0);

-- 47. Weekend vs weekday average order value
SELECT
    CASE WHEN DAYOFWEEK(order_date) IN (1,7) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    ROUND(AVG(sales),2) AS avg_sales
FROM orders GROUP BY day_type;

-- 48. Category contribution to total profit (%)
SELECT category, SUM(profit) AS category_profit,
       ROUND(SUM(profit) * 100.0 / (SELECT SUM(profit) FROM orders), 2) AS pct_of_total_profit
FROM orders GROUP BY category;

-- 49. Customers who ordered in every year present in the dataset
SELECT customer_id
FROM orders
GROUP BY customer_id
HAVING COUNT(DISTINCT YEAR(order_date)) = (SELECT COUNT(DISTINCT YEAR(order_date)) FROM orders);

-- 50. Stored procedure: get KPI summary for a given year (MySQL syntax)
DELIMITER //
CREATE PROCEDURE GetYearlyKPIs(IN target_year INT)
BEGIN
    SELECT
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(sales) AS total_sales,
        SUM(profit) AS total_profit,
        ROUND(SUM(profit)/SUM(sales), 4) AS profit_margin
    FROM orders
    WHERE YEAR(order_date) = target_year;
END //
DELIMITER ;

-- CALL GetYearlyKPIs(2024);
