-- =============================================================================
-- InsightPulse — Transformations SQL
-- =============================================================================
-- Documents the SQL-level transformations applied.
-- The primary transformations are run via Python (src/transformation/transformer.py).
-- This file provides equivalent SQL for reference / manual execution.
-- =============================================================================

-- ---------------------------------------------------------------------------
-- TRANSFORMATION 1: Populate dim_date from stg_transactions
-- ---------------------------------------------------------------------------
INSERT INTO dim_date (date_id, full_date, year, quarter, month, month_name, week, day_of_week, day_name, is_weekend)
SELECT DISTINCT
    TO_CHAR(invoice_date, 'YYYYMMDD')::INTEGER       AS date_id,
    invoice_date::DATE                               AS full_date,
    EXTRACT(YEAR FROM invoice_date)::SMALLINT        AS year,
    EXTRACT(QUARTER FROM invoice_date)::SMALLINT     AS quarter,
    EXTRACT(MONTH FROM invoice_date)::SMALLINT       AS month,
    TO_CHAR(invoice_date, 'Month')                   AS month_name,
    EXTRACT(WEEK FROM invoice_date)::SMALLINT        AS week,
    EXTRACT(ISODOW FROM invoice_date)::SMALLINT      AS day_of_week,
    TO_CHAR(invoice_date, 'Day')                     AS day_name,
    EXTRACT(ISODOW FROM invoice_date) IN (6, 7)      AS is_weekend
FROM stg_transactions
ON CONFLICT (date_id) DO NOTHING;

-- ---------------------------------------------------------------------------
-- TRANSFORMATION 2: Populate dim_region from stg_transactions
-- ---------------------------------------------------------------------------
INSERT INTO dim_region (region_id, country, total_revenue, total_orders, total_customers)
SELECT
    ROW_NUMBER() OVER (ORDER BY SUM(revenue) DESC)  AS region_id,
    country,
    ROUND(SUM(revenue), 2)                          AS total_revenue,
    COUNT(DISTINCT invoice_no)                      AS total_orders,
    COUNT(DISTINCT customer_id)                     AS total_customers
FROM stg_transactions
GROUP BY country
ON CONFLICT (country) DO UPDATE
    SET total_revenue   = EXCLUDED.total_revenue,
        total_orders    = EXCLUDED.total_orders,
        total_customers = EXCLUDED.total_customers;

-- ---------------------------------------------------------------------------
-- TRANSFORMATION 3: Populate dim_customer
-- ---------------------------------------------------------------------------
INSERT INTO dim_customer (customer_id, country, first_order_date, last_order_date, total_orders, total_revenue, avg_order_value, is_repeat_customer)
SELECT
    customer_id,
    MODE() WITHIN GROUP (ORDER BY country)         AS country,
    MIN(invoice_date)                              AS first_order_date,
    MAX(invoice_date)                              AS last_order_date,
    COUNT(DISTINCT invoice_no)                     AS total_orders,
    ROUND(SUM(revenue), 2)                         AS total_revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value,
    COUNT(DISTINCT invoice_no) > 1                 AS is_repeat_customer
FROM stg_transactions
GROUP BY customer_id
ON CONFLICT (customer_id) DO UPDATE
    SET last_order_date    = EXCLUDED.last_order_date,
        total_orders       = EXCLUDED.total_orders,
        total_revenue      = EXCLUDED.total_revenue,
        avg_order_value    = EXCLUDED.avg_order_value,
        is_repeat_customer = EXCLUDED.is_repeat_customer;

-- ---------------------------------------------------------------------------
-- TRANSFORMATION 4: Populate dim_product
-- ---------------------------------------------------------------------------
INSERT INTO dim_product (stock_code, description, avg_unit_price, total_quantity_sold, total_revenue)
SELECT
    stock_code,
    MODE() WITHIN GROUP (ORDER BY description)    AS description,
    ROUND(AVG(unit_price), 4)                     AS avg_unit_price,
    SUM(quantity)                                 AS total_quantity_sold,
    ROUND(SUM(revenue), 2)                        AS total_revenue
FROM stg_transactions
GROUP BY stock_code
ON CONFLICT (stock_code) DO UPDATE
    SET avg_unit_price     = EXCLUDED.avg_unit_price,
        total_quantity_sold = EXCLUDED.total_quantity_sold,
        total_revenue      = EXCLUDED.total_revenue;

-- ---------------------------------------------------------------------------
-- TRANSFORMATION 5: Populate fact_sales from staging
-- ---------------------------------------------------------------------------
INSERT INTO fact_sales (sale_id, invoice_no, stock_code, customer_id, date_id, region_id, quantity, unit_price, revenue, year_month)
SELECT
    ROW_NUMBER() OVER ()                                        AS sale_id,
    s.invoice_no,
    s.stock_code,
    s.customer_id,
    TO_CHAR(s.invoice_date, 'YYYYMMDD')::INTEGER                AS date_id,
    r.region_id,
    s.quantity,
    s.unit_price,
    s.revenue,
    TO_CHAR(s.invoice_date, 'YYYY-MM')                          AS year_month
FROM stg_transactions s
JOIN dim_region r ON s.country = r.country;
