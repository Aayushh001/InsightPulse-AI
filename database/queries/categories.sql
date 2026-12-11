-- =============================================================================
-- Categories Analysis Queries
-- =============================================================================
-- NOTE: The UCI Online Retail II dataset does not have a product category column.
-- Products are identified by StockCode and Description only.
-- Category-like groupings are approximated here using stock code patterns and
-- description keyword matching.
-- =============================================================================

-- Q1: Stock Code Prefix Groups (Proxy for Categories)
-- UK-market retail stock codes often share letter prefixes that group product types
SELECT
    CASE
        WHEN stock_code ~ '^[0-9]'              THEN 'Numeric Code (General)'
        WHEN stock_code ~ '^C'                   THEN 'C-Series'
        WHEN stock_code ~ '^S'                   THEN 'S-Series'
        WHEN stock_code ~ '^POST'                THEN 'Postage/Shipping'
        WHEN stock_code ~ '^BANK'                THEN 'Bank Charges'
        WHEN stock_code ~ '^GIFT'                THEN 'Gift Vouchers'
        ELSE 'Other'
    END AS product_group,
    COUNT(DISTINCT stock_code)           AS unique_products,
    ROUND(SUM(revenue), 2)               AS total_revenue,
    SUM(quantity)                        AS total_quantity,
    COUNT(DISTINCT invoice_no)           AS total_orders
FROM fact_sales
GROUP BY 1
ORDER BY total_revenue DESC;

-- Q2: Description Keyword Groups (Gift / Home / Vintage / Christmas etc.)
SELECT
    CASE
        WHEN UPPER(p.description) LIKE '%CHRISTMAS%' OR UPPER(p.description) LIKE '%XMAS%' THEN 'Christmas'
        WHEN UPPER(p.description) LIKE '%GIFT%'                                            THEN 'Gift'
        WHEN UPPER(p.description) LIKE '%HOME%' OR UPPER(p.description) LIKE '%HOUSE%'     THEN 'Home'
        WHEN UPPER(p.description) LIKE '%BAG%'                                             THEN 'Bags'
        WHEN UPPER(p.description) LIKE '%CANDLE%' OR UPPER(p.description) LIKE '%LANTERN%' THEN 'Lighting'
        WHEN UPPER(p.description) LIKE '%HEART%'                                           THEN 'Heart Motif'
        WHEN UPPER(p.description) LIKE '%VINTAGE%'                                         THEN 'Vintage'
        WHEN UPPER(p.description) LIKE '%BOTTLE%' OR UPPER(p.description) LIKE '%JAR%'     THEN 'Containers'
        WHEN UPPER(p.description) LIKE '%BIRD%' OR UPPER(p.description) LIKE '%RABBIT%'    THEN 'Animal Motif'
        ELSE 'General Merchandise'
    END AS keyword_category,
    COUNT(DISTINCT f.stock_code)          AS unique_products,
    ROUND(SUM(f.revenue), 2)              AS total_revenue,
    SUM(f.quantity)                       AS total_quantity,
    COUNT(DISTINCT f.invoice_no)          AS total_orders,
    COUNT(DISTINCT f.customer_id)         AS unique_customers,
    ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER () * 100, 2) AS revenue_share_pct
FROM fact_sales f
JOIN dim_product p ON f.stock_code = p.stock_code
GROUP BY 1
ORDER BY total_revenue DESC;

-- Q3: Keyword Category by Month (Seasonality)
SELECT
    f.year_month,
    CASE
        WHEN UPPER(p.description) LIKE '%CHRISTMAS%' OR UPPER(p.description) LIKE '%XMAS%' THEN 'Christmas'
        WHEN UPPER(p.description) LIKE '%GIFT%'                                            THEN 'Gift'
        ELSE 'General Merchandise'
    END AS keyword_category,
    ROUND(SUM(f.revenue), 2) AS monthly_revenue
FROM fact_sales f
JOIN dim_product p ON f.stock_code = p.stock_code
GROUP BY f.year_month, 2
ORDER BY f.year_month;
