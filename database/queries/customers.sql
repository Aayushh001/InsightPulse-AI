-- =============================================================================
-- Customer Analytics Queries
-- =============================================================================

-- Q1: Customer Overview
SELECT
    COUNT(DISTINCT customer_id)                            AS total_customers,
    COUNT(DISTINCT CASE WHEN is_repeat_customer THEN customer_id END) AS repeat_customers,
    ROUND(
        COUNT(DISTINCT CASE WHEN is_repeat_customer THEN customer_id END)::NUMERIC
        / NULLIF(COUNT(DISTINCT customer_id), 0) * 100, 2
    )                                                      AS repeat_rate_pct,
    ROUND(AVG(total_revenue), 2)                           AS avg_customer_revenue,
    ROUND(AVG(total_orders), 2)                            AS avg_orders_per_customer,
    ROUND(AVG(avg_order_value), 2)                         AS avg_aov
FROM dim_customer;

-- Q2: Customer Segments Distribution
SELECT
    customer_segment,
    COUNT(*)                          AS customer_count,
    ROUND(SUM(total_revenue), 2)      AS segment_revenue,
    ROUND(AVG(total_revenue), 2)      AS avg_revenue,
    ROUND(AVG(total_orders), 2)       AS avg_orders,
    ROUND(COUNT(*)::NUMERIC / SUM(COUNT(*)) OVER () * 100, 2) AS pct_of_customers,
    ROUND(SUM(total_revenue) / SUM(SUM(total_revenue)) OVER () * 100, 2) AS pct_of_revenue
FROM dim_customer
GROUP BY customer_segment
ORDER BY segment_revenue DESC;

-- Q3: New vs Returning Customers by Month
WITH monthly_first AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', first_order_date) AS first_month
    FROM dim_customer
),
monthly_activity AS (
    SELECT
        f.customer_id,
        DATE_TRUNC('month', dd.full_date) AS activity_month,
        mf.first_month
    FROM fact_sales f
    JOIN dim_date dd ON f.date_id = dd.date_id
    JOIN monthly_first mf ON f.customer_id = mf.customer_id
    GROUP BY f.customer_id, DATE_TRUNC('month', dd.full_date), mf.first_month
)
SELECT
    activity_month,
    COUNT(DISTINCT CASE WHEN activity_month = first_month THEN customer_id END) AS new_customers,
    COUNT(DISTINCT CASE WHEN activity_month > first_month  THEN customer_id END) AS returning_customers,
    COUNT(DISTINCT customer_id) AS total_customers
FROM monthly_activity
GROUP BY activity_month
ORDER BY activity_month;

-- Q4: Top 20 Customers by Revenue (with window functions)
SELECT
    customer_id,
    country,
    ROUND(total_revenue, 2) AS total_revenue,
    total_orders,
    ROUND(avg_order_value, 2) AS avg_order_value,
    customer_segment,
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank,
    ROUND(total_revenue / SUM(total_revenue) OVER () * 100, 4) AS revenue_share_pct
FROM dim_customer
ORDER BY total_revenue DESC
LIMIT 20;

-- Q5: Average Revenue Per Customer by Country
SELECT
    country,
    COUNT(customer_id)          AS customer_count,
    ROUND(SUM(total_revenue), 2) AS country_revenue,
    ROUND(AVG(total_revenue), 2) AS avg_revenue_per_customer,
    ROUND(AVG(total_orders), 2)  AS avg_orders_per_customer
FROM dim_customer
GROUP BY country
HAVING COUNT(customer_id) >= 5
ORDER BY avg_revenue_per_customer DESC;

-- Q6: Customer Purchase Frequency Distribution
SELECT
    CASE
        WHEN total_orders = 1  THEN '1 order'
        WHEN total_orders <= 3 THEN '2-3 orders'
        WHEN total_orders <= 5 THEN '4-5 orders'
        WHEN total_orders <= 10 THEN '6-10 orders'
        ELSE '10+ orders'
    END AS frequency_bucket,
    COUNT(*)                     AS customer_count,
    ROUND(AVG(total_revenue), 2) AS avg_revenue
FROM dim_customer
GROUP BY 1
ORDER BY MIN(total_orders);

-- Q7: Customer Lifetime Value (proxy using total_revenue)
WITH ranked AS (
    SELECT
        customer_id,
        total_revenue,
        total_orders,
        NTILE(4) OVER (ORDER BY total_revenue) AS quartile
    FROM dim_customer
)
SELECT
    CASE quartile
        WHEN 1 THEN 'Q1 (Bottom 25%)'
        WHEN 2 THEN 'Q2'
        WHEN 3 THEN 'Q3'
        WHEN 4 THEN 'Q4 (Top 25%)'
    END AS clv_quartile,
    COUNT(*)                     AS customer_count,
    ROUND(AVG(total_revenue), 2) AS avg_clv,
    ROUND(MIN(total_revenue), 2) AS min_clv,
    ROUND(MAX(total_revenue), 2) AS max_clv
FROM ranked
GROUP BY quartile
ORDER BY quartile;
