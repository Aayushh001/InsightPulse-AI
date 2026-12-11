-- =============================================================================
-- Profitability Analysis Queries
-- =============================================================================
-- NOTE: The UCI Online Retail II dataset does not contain cost data.
-- Therefore, gross profit and profit margin cannot be calculated directly.
-- This file contains proxy analyses: revenue concentration, AOV analysis,
-- and high-value product/customer identification.
-- =============================================================================

-- Q1: Revenue per Order (Average Order Value Trend)
SELECT
    f.year_month,
    ROUND(SUM(f.revenue), 2)                              AS total_revenue,
    COUNT(DISTINCT f.invoice_no)                          AS total_orders,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS aov,
    LAG(ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2))
        OVER (ORDER BY f.year_month)                      AS prev_aov,
    ROUND(
        (ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2)
        - LAG(ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2)) OVER (ORDER BY f.year_month))
        / NULLIF(LAG(ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2)) OVER (ORDER BY f.year_month), 0) * 100,
        2
    )                                                     AS aov_mom_change_pct
FROM fact_sales f
GROUP BY f.year_month
ORDER BY f.year_month;

-- Q2: Revenue Concentration — Top 20% Customers Contribution
WITH customer_rev AS (
    SELECT
        customer_id,
        total_revenue,
        NTILE(5) OVER (ORDER BY total_revenue DESC) AS quintile
    FROM dim_customer
),
quintile_summary AS (
    SELECT
        quintile,
        COUNT(*) AS customer_count,
        ROUND(SUM(total_revenue), 2) AS quintile_revenue
    FROM customer_rev
    GROUP BY quintile
)
SELECT
    quintile,
    customer_count,
    quintile_revenue,
    ROUND(quintile_revenue / SUM(quintile_revenue) OVER () * 100, 2) AS revenue_share_pct,
    ROUND(SUM(quintile_revenue) OVER (ORDER BY quintile_revenue DESC) / SUM(quintile_revenue) OVER () * 100, 2) AS cumulative_share_pct
FROM quintile_summary
ORDER BY quintile;

-- Q3: Revenue per Unit (Price Sensitivity)
SELECT
    CASE
        WHEN unit_price < 1   THEN 'Under £1'
        WHEN unit_price < 5   THEN '£1 - £5'
        WHEN unit_price < 10  THEN '£5 - £10'
        WHEN unit_price < 25  THEN '£10 - £25'
        WHEN unit_price < 50  THEN '£25 - £50'
        ELSE 'Over £50'
    END AS price_tier,
    COUNT(*)                     AS line_items,
    SUM(quantity)                AS total_quantity,
    ROUND(SUM(revenue), 2)       AS total_revenue,
    ROUND(AVG(unit_price), 4)    AS avg_unit_price,
    COUNT(DISTINCT customer_id)  AS unique_customers
FROM fact_sales
GROUP BY 1
ORDER BY MIN(unit_price);

-- Q4: High-Value Orders (Top 1%)
WITH order_rev AS (
    SELECT
        invoice_no,
        customer_id,
        ROUND(SUM(revenue), 2)   AS order_revenue,
        SUM(quantity)            AS order_quantity,
        COUNT(stock_code)        AS line_items
    FROM fact_sales
    GROUP BY invoice_no, customer_id
),
ranked AS (
    SELECT
        *,
        PERCENT_RANK() OVER (ORDER BY order_revenue DESC) AS pct_rank
    FROM order_rev
)
SELECT * FROM ranked
WHERE pct_rank <= 0.01
ORDER BY order_revenue DESC;

-- Q5: Revenue per Customer by Segment (Deep Dive)
SELECT
    c.customer_segment,
    COUNT(DISTINCT f.customer_id)                                  AS customers,
    ROUND(SUM(f.revenue), 2)                                       AS total_revenue,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.customer_id), 2)       AS revenue_per_customer,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2)        AS avg_order_value,
    COUNT(DISTINCT f.invoice_no)                                   AS total_orders,
    ROUND(COUNT(DISTINCT f.invoice_no)::NUMERIC / COUNT(DISTINCT f.customer_id), 2) AS orders_per_customer
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_segment
ORDER BY revenue_per_customer DESC;
