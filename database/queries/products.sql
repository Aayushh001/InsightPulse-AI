-- =============================================================================
-- Product Analytics Queries
-- =============================================================================

-- Q1: Top 20 Products by Revenue (with Pareto cumulative share)
WITH product_rev AS (
    SELECT
        f.stock_code,
        p.description,
        ROUND(SUM(f.revenue), 2)          AS total_revenue,
        SUM(f.quantity)                   AS total_quantity,
        COUNT(DISTINCT f.invoice_no)      AS total_orders,
        COUNT(DISTINCT f.customer_id)     AS unique_customers
    FROM fact_sales f
    JOIN dim_product p ON f.stock_code = p.stock_code
    GROUP BY f.stock_code, p.description
),
pareto AS (
    SELECT
        *,
        RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank,
        ROUND(
            SUM(total_revenue) OVER (ORDER BY total_revenue DESC)
            / SUM(total_revenue) OVER () * 100,
            2
        ) AS cumulative_revenue_pct
    FROM product_rev
)
SELECT * FROM pareto
ORDER BY revenue_rank
LIMIT 20;

-- Q2: Bottom 20 Products (Slow Movers)
SELECT
    f.stock_code,
    p.description,
    ROUND(SUM(f.revenue), 2)     AS total_revenue,
    SUM(f.quantity)              AS total_quantity,
    COUNT(DISTINCT f.invoice_no) AS total_orders,
    ROUND(AVG(f.unit_price), 4)  AS avg_unit_price
FROM fact_sales f
JOIN dim_product p ON f.stock_code = p.stock_code
GROUP BY f.stock_code, p.description
HAVING SUM(f.revenue) > 0
ORDER BY total_revenue ASC
LIMIT 20;

-- Q3: Product Revenue Contribution (80/20 Analysis)
WITH product_rev AS (
    SELECT
        f.stock_code,
        p.description,
        SUM(f.revenue) AS total_revenue
    FROM fact_sales f
    JOIN dim_product p ON f.stock_code = p.stock_code
    GROUP BY f.stock_code, p.description
),
cum AS (
    SELECT
        *,
        SUM(total_revenue) OVER (ORDER BY total_revenue DESC) AS cum_revenue,
        SUM(total_revenue) OVER ()                            AS grand_total,
        ROW_NUMBER() OVER (ORDER BY total_revenue DESC)       AS rn,
        COUNT(*) OVER ()                                      AS total_products
    FROM product_rev
)
SELECT
    stock_code,
    description,
    ROUND(total_revenue, 2)                           AS total_revenue,
    ROUND(cum_revenue / grand_total * 100, 2)         AS cumulative_pct,
    ROUND(rn::NUMERIC / total_products * 100, 2)      AS product_pct,
    CASE WHEN cum_revenue / grand_total <= 0.80 THEN 'Top 80% Revenue' ELSE 'Bottom 20% Revenue' END AS pareto_group
FROM cum
ORDER BY total_revenue DESC;

-- Q4: Product Performance by Month (Top 10)
SELECT
    f.year_month,
    f.stock_code,
    p.description,
    ROUND(SUM(f.revenue), 2)     AS monthly_revenue,
    SUM(f.quantity)              AS monthly_quantity,
    RANK() OVER (PARTITION BY f.year_month ORDER BY SUM(f.revenue) DESC) AS monthly_rank
FROM fact_sales f
JOIN dim_product p ON f.stock_code = p.stock_code
GROUP BY f.year_month, f.stock_code, p.description
HAVING RANK() OVER (PARTITION BY f.year_month ORDER BY SUM(f.revenue) DESC) <= 10
ORDER BY f.year_month, monthly_rank;

-- Q5: Products Sold in Only One Order (Very Slow Movers)
SELECT
    f.stock_code,
    p.description,
    COUNT(DISTINCT f.invoice_no) AS order_count,
    ROUND(SUM(f.revenue), 2)     AS total_revenue
FROM fact_sales f
JOIN dim_product p ON f.stock_code = p.stock_code
GROUP BY f.stock_code, p.description
HAVING COUNT(DISTINCT f.invoice_no) = 1
ORDER BY total_revenue DESC;

-- Q6: Average Unit Price Trend for Top 5 Products
WITH top5 AS (
    SELECT stock_code
    FROM fact_sales
    GROUP BY stock_code
    ORDER BY SUM(revenue) DESC
    LIMIT 5
)
SELECT
    f.year_month,
    f.stock_code,
    ROUND(AVG(f.unit_price), 4) AS avg_unit_price,
    SUM(f.quantity)              AS total_quantity
FROM fact_sales f
WHERE f.stock_code IN (SELECT stock_code FROM top5)
GROUP BY f.year_month, f.stock_code
ORDER BY f.year_month, f.stock_code;
