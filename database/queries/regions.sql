-- =============================================================================
-- Regional Analytics Queries
-- =============================================================================

-- Q1: Revenue by Region / Country
SELECT
    r.country,
    ROUND(SUM(f.revenue), 2)              AS total_revenue,
    COUNT(DISTINCT f.invoice_no)          AS total_orders,
    COUNT(DISTINCT f.customer_id)         AS total_customers,
    SUM(f.quantity)                       AS total_quantity,
    ROUND(AVG(f.revenue), 2)              AS avg_line_value,
    ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER () * 100, 2) AS revenue_share_pct,
    RANK() OVER (ORDER BY SUM(f.revenue) DESC)    AS revenue_rank
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.country
ORDER BY total_revenue DESC;

-- Q2: Top 10 Countries by Revenue
SELECT
    r.country,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    COUNT(DISTINCT f.customer_id) AS customers
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.country
ORDER BY total_revenue DESC
LIMIT 10;

-- Q3: Monthly Revenue by Country (Pivot-like using CASE)
SELECT
    f.year_month,
    ROUND(SUM(CASE WHEN r.country = 'United Kingdom' THEN f.revenue ELSE 0 END), 2) AS uk_revenue,
    ROUND(SUM(CASE WHEN r.country = 'Germany'        THEN f.revenue ELSE 0 END), 2) AS germany_revenue,
    ROUND(SUM(CASE WHEN r.country = 'France'         THEN f.revenue ELSE 0 END), 2) AS france_revenue,
    ROUND(SUM(CASE WHEN r.country = 'Netherlands'    THEN f.revenue ELSE 0 END), 2) AS netherlands_revenue,
    ROUND(SUM(CASE WHEN r.country NOT IN ('United Kingdom','Germany','France','Netherlands') THEN f.revenue ELSE 0 END), 2) AS other_revenue
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY f.year_month
ORDER BY f.year_month;

-- Q4: Average Order Value by Country
SELECT
    r.country,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS avg_order_value,
    COUNT(DISTINCT f.invoice_no) AS total_orders
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.country
HAVING COUNT(DISTINCT f.invoice_no) >= 10
ORDER BY avg_order_value DESC;

-- Q5: Regional Growth (YoY)
WITH regional_yearly AS (
    SELECT
        r.country,
        d.year,
        ROUND(SUM(f.revenue), 2) AS yearly_revenue
    FROM fact_sales f
    JOIN dim_region r ON f.region_id = r.region_id
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY r.country, d.year
)
SELECT
    country,
    year,
    yearly_revenue,
    LAG(yearly_revenue) OVER (PARTITION BY country ORDER BY year) AS prev_year_revenue,
    ROUND(
        (yearly_revenue - LAG(yearly_revenue) OVER (PARTITION BY country ORDER BY year))
        / NULLIF(LAG(yearly_revenue) OVER (PARTITION BY country ORDER BY year), 0) * 100,
        2
    ) AS yoy_growth_pct
FROM regional_yearly
ORDER BY country, year;
