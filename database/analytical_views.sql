-- =============================================================================
-- InsightPulse — Analytical Views
-- =============================================================================
-- These views power the Power BI dashboard and SQL query library.
-- All views are built on top of fact_sales + dimension tables.
-- =============================================================================

-- ---------------------------------------------------------------------------
-- VIEW: v_monthly_revenue
-- Monthly revenue, order count, customer count, MoM growth
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_monthly_revenue AS
WITH monthly AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        CONCAT(d.year, '-', LPAD(d.month::TEXT, 2, '0')) AS year_month,
        SUM(f.revenue)                      AS total_revenue,
        COUNT(DISTINCT f.invoice_no)        AS total_orders,
        COUNT(DISTINCT f.customer_id)       AS total_customers,
        SUM(f.quantity)                     AS total_quantity
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year, d.month, d.month_name
)
SELECT
    *,
    LAG(total_revenue) OVER (ORDER BY year, month)   AS prev_month_revenue,
    ROUND(
        (total_revenue - LAG(total_revenue) OVER (ORDER BY year, month))
        / NULLIF(LAG(total_revenue) OVER (ORDER BY year, month), 0) * 100,
        2
    )                                                 AS mom_growth_pct,
    SUM(total_revenue) OVER (ORDER BY year, month)   AS cumulative_revenue,
    AVG(total_revenue) OVER (
        ORDER BY year, month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    )                                                 AS rolling_3m_avg_revenue
FROM monthly
ORDER BY year, month;

-- ---------------------------------------------------------------------------
-- VIEW: v_revenue_by_category
-- Revenue by country/region (product categories not in raw data)
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_revenue_by_region AS
SELECT
    r.country,
    SUM(f.revenue)                   AS total_revenue,
    COUNT(DISTINCT f.invoice_no)     AS total_orders,
    COUNT(DISTINCT f.customer_id)    AS total_customers,
    SUM(f.quantity)                  AS total_quantity,
    ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER () * 100, 2) AS revenue_share_pct,
    RANK() OVER (ORDER BY SUM(f.revenue) DESC) AS revenue_rank
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.country
ORDER BY total_revenue DESC;

-- ---------------------------------------------------------------------------
-- VIEW: v_product_performance
-- Top products by revenue, quantity, and revenue contribution
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_product_performance AS
WITH product_rev AS (
    SELECT
        f.stock_code,
        p.description,
        SUM(f.revenue)               AS total_revenue,
        SUM(f.quantity)              AS total_quantity,
        COUNT(DISTINCT f.invoice_no) AS total_orders,
        COUNT(DISTINCT f.customer_id)AS total_customers,
        AVG(f.unit_price)            AS avg_unit_price
    FROM fact_sales f
    JOIN dim_product p ON f.stock_code = p.stock_code
    GROUP BY f.stock_code, p.description
),
total AS (SELECT SUM(total_revenue) AS grand_total FROM product_rev)
SELECT
    pr.*,
    ROUND(pr.total_revenue / t.grand_total * 100, 4) AS revenue_contribution_pct,
    RANK() OVER (ORDER BY pr.total_revenue DESC)      AS revenue_rank,
    RANK() OVER (ORDER BY pr.total_quantity DESC)     AS quantity_rank,
    SUM(pr.total_revenue) OVER (ORDER BY pr.total_revenue DESC) AS cumulative_revenue
FROM product_rev pr, total t
ORDER BY total_revenue DESC;

-- ---------------------------------------------------------------------------
-- VIEW: v_customer_analytics
-- Customer summary with RFM segment
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_customer_analytics AS
SELECT
    c.customer_id,
    c.country,
    c.first_order_date,
    c.last_order_date,
    c.total_orders,
    c.total_revenue,
    c.avg_order_value,
    c.is_repeat_customer,
    c.customer_segment,
    r.recency,
    r.frequency,
    r.monetary,
    r.r_score,
    r.f_score,
    r.m_score,
    r.rfm_score,
    r.rfm_segment
FROM dim_customer c
LEFT JOIN rfm_analysis r ON c.customer_id = r.customer_id;

-- ---------------------------------------------------------------------------
-- VIEW: v_cohort_analysis
-- Monthly cohort: customers by first-purchase month
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_cohort_analysis AS
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(invoice_date)) AS cohort_month
    FROM stg_transactions
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT
        s.customer_id,
        DATE_TRUNC('month', s.invoice_date) AS activity_month,
        fp.cohort_month
    FROM stg_transactions s
    JOIN first_purchase fp ON s.customer_id = fp.customer_id
    GROUP BY s.customer_id, DATE_TRUNC('month', s.invoice_date), fp.cohort_month
)
SELECT
    cohort_month,
    activity_month,
    EXTRACT(EPOCH FROM (activity_month - cohort_month)) / (30 * 24 * 3600) AS months_since_acquisition,
    COUNT(DISTINCT customer_id) AS active_customers
FROM monthly_activity
GROUP BY cohort_month, activity_month
ORDER BY cohort_month, activity_month;

-- ---------------------------------------------------------------------------
-- VIEW: v_daily_revenue
-- Daily revenue trend
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_daily_revenue AS
SELECT
    d.full_date,
    d.year,
    d.month,
    d.day_name,
    d.is_weekend,
    SUM(f.revenue)               AS daily_revenue,
    COUNT(DISTINCT f.invoice_no) AS daily_orders,
    COUNT(DISTINCT f.customer_id)AS daily_customers,
    SUM(f.quantity)              AS daily_quantity,
    AVG(SUM(f.revenue)) OVER (
        ORDER BY d.full_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    )                            AS rolling_7d_avg
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.full_date, d.year, d.month, d.day_name, d.is_weekend
ORDER BY d.full_date;

-- ---------------------------------------------------------------------------
-- VIEW: v_executive_summary
-- Single-row KPI summary for executive dashboard
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_executive_summary AS
SELECT
    COUNT(DISTINCT f.invoice_no)                      AS total_orders,
    COUNT(DISTINCT f.customer_id)                     AS total_customers,
    COUNT(DISTINCT f.stock_code)                      AS total_products,
    SUM(f.revenue)                                    AS total_revenue,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS avg_order_value,
    COUNT(DISTINCT CASE WHEN c.is_repeat_customer THEN f.customer_id END) AS repeat_customers,
    ROUND(
        COUNT(DISTINCT CASE WHEN c.is_repeat_customer THEN f.customer_id END)::NUMERIC
        / NULLIF(COUNT(DISTINCT f.customer_id), 0) * 100,
        2
    )                                                 AS repeat_customer_rate_pct
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id;
