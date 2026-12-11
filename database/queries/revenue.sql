-- =============================================================================
-- Revenue Analysis Queries
-- =============================================================================
-- These queries demonstrate intermediate/advanced SQL on the InsightPulse
-- star schema built from the UCI Online Retail II dataset.
-- =============================================================================

-- Q1: Total Revenue
SELECT
    ROUND(SUM(revenue), 2)               AS total_revenue,
    COUNT(DISTINCT invoice_no)           AS total_orders,
    COUNT(DISTINCT customer_id)          AS total_customers,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value
FROM fact_sales;

-- Q2: Revenue by Year
SELECT
    d.year,
    ROUND(SUM(f.revenue), 2)             AS total_revenue,
    COUNT(DISTINCT f.invoice_no)         AS total_orders,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS aov
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year
ORDER BY d.year;

-- Q3: Monthly Revenue with MoM Growth (Window Functions)
WITH monthly AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        ROUND(SUM(f.revenue), 2)             AS monthly_revenue,
        COUNT(DISTINCT f.invoice_no)         AS monthly_orders
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year, d.month, d.month_name
),
with_growth AS (
    SELECT
        *,
        LAG(monthly_revenue) OVER (ORDER BY year, month) AS prev_revenue,
        ROUND(
            (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY year, month))
            / NULLIF(LAG(monthly_revenue) OVER (ORDER BY year, month), 0) * 100,
            2
        ) AS mom_growth_pct
    FROM monthly
)
SELECT
    year,
    month,
    month_name,
    monthly_revenue,
    monthly_orders,
    prev_revenue,
    mom_growth_pct,
    ROUND(AVG(monthly_revenue) OVER (ORDER BY year, month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3m_avg,
    ROUND(SUM(monthly_revenue) OVER (ORDER BY year, month), 2) AS cumulative_revenue
FROM with_growth
ORDER BY year, month;

-- Q4: Year-over-Year Revenue Growth
WITH yearly AS (
    SELECT
        d.year,
        ROUND(SUM(f.revenue), 2) AS yearly_revenue
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year
)
SELECT
    year,
    yearly_revenue,
    LAG(yearly_revenue) OVER (ORDER BY year)      AS prev_year_revenue,
    ROUND(
        (yearly_revenue - LAG(yearly_revenue) OVER (ORDER BY year))
        / NULLIF(LAG(yearly_revenue) OVER (ORDER BY year), 0) * 100,
        2
    )                                              AS yoy_growth_pct
FROM yearly
ORDER BY year;

-- Q5: Revenue by Day of Week
SELECT
    d.day_name,
    d.day_of_week,
    ROUND(SUM(f.revenue), 2)         AS total_revenue,
    COUNT(DISTINCT f.invoice_no)     AS total_orders,
    ROUND(AVG(f.revenue), 2)         AS avg_line_revenue
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.day_name, d.day_of_week
ORDER BY d.day_of_week;

-- Q6: Revenue by Quarter
SELECT
    d.year,
    d.quarter,
    CONCAT(d.year, ' Q', d.quarter)  AS year_quarter,
    ROUND(SUM(f.revenue), 2)         AS quarterly_revenue,
    COUNT(DISTINCT f.invoice_no)     AS quarterly_orders,
    COUNT(DISTINCT f.customer_id)    AS quarterly_customers
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.quarter
ORDER BY d.year, d.quarter;

-- Q7: Running Total Revenue with Ranking
SELECT
    year_month,
    ROUND(SUM(revenue), 2) AS monthly_revenue,
    ROUND(SUM(SUM(revenue)) OVER (ORDER BY year_month), 2) AS running_total,
    RANK() OVER (ORDER BY SUM(revenue) DESC) AS revenue_rank_all_months
FROM fact_sales
GROUP BY year_month
ORDER BY year_month;
