-- =============================================================================
-- InsightPulse — PostgreSQL Schema
-- =============================================================================
-- Star schema for the Online Retail II e-commerce analytics platform.
-- This script creates:
--   • Staging table (raw load target)
--   • Dimension tables: dim_date, dim_customer, dim_product, dim_region
--   • Fact table: fact_sales
--   • RFM analysis table
-- =============================================================================

-- Enable uuid extension (optional, not used here but good practice)
-- CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ---------------------------------------------------------------------------
-- Drop tables if re-running (development convenience)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS fact_sales CASCADE;
DROP TABLE IF EXISTS rfm_analysis CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_region CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS stg_transactions CASCADE;

-- =============================================================================
-- STAGING TABLE
-- =============================================================================
CREATE TABLE stg_transactions (
    stg_id          BIGSERIAL PRIMARY KEY,
    invoice_no      VARCHAR(20)      NOT NULL,
    stock_code      VARCHAR(20)      NOT NULL,
    description     TEXT,
    quantity        INTEGER          NOT NULL,
    invoice_date    TIMESTAMP        NOT NULL,
    unit_price      NUMERIC(12, 4)   NOT NULL,
    customer_id     INTEGER          NOT NULL,
    country         VARCHAR(100)     NOT NULL,
    revenue         NUMERIC(14, 2)   NOT NULL,
    year_month      VARCHAR(7),
    source_sheet    VARCHAR(50),
    loaded_at       TIMESTAMP        DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE stg_transactions IS 'Staging table — cleaned raw transactions before star schema load';

-- =============================================================================
-- DIMENSION: dim_date
-- =============================================================================
CREATE TABLE dim_date (
    date_id         INTEGER          PRIMARY KEY,  -- YYYYMMDD integer
    full_date       DATE             NOT NULL UNIQUE,
    year            SMALLINT         NOT NULL,
    quarter         SMALLINT         NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month           SMALLINT         NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name      VARCHAR(10)      NOT NULL,
    week            SMALLINT         NOT NULL,
    day_of_week     SMALLINT         NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),
    day_name        VARCHAR(10)      NOT NULL,
    is_weekend      BOOLEAN          NOT NULL DEFAULT FALSE
);

COMMENT ON TABLE dim_date IS 'Date dimension — one row per calendar day';
CREATE INDEX idx_dim_date_year_month ON dim_date (year, month);
CREATE INDEX idx_dim_date_full_date  ON dim_date (full_date);

-- =============================================================================
-- DIMENSION: dim_region
-- =============================================================================
CREATE TABLE dim_region (
    region_id       INTEGER          PRIMARY KEY,
    country         VARCHAR(100)     NOT NULL UNIQUE,
    total_revenue   NUMERIC(14, 2),
    total_orders    INTEGER,
    total_customers INTEGER
);

COMMENT ON TABLE dim_region IS 'Region dimension — one row per country';
CREATE INDEX idx_dim_region_country ON dim_region (country);

-- =============================================================================
-- DIMENSION: dim_customer
-- =============================================================================
CREATE TABLE dim_customer (
    customer_id         INTEGER          PRIMARY KEY,
    country             VARCHAR(100),
    first_order_date    TIMESTAMP,
    last_order_date     TIMESTAMP,
    total_orders        INTEGER          NOT NULL DEFAULT 0,
    total_revenue       NUMERIC(14, 2)   NOT NULL DEFAULT 0,
    avg_order_value     NUMERIC(14, 2),
    is_repeat_customer  BOOLEAN          NOT NULL DEFAULT FALSE,
    customer_segment    VARCHAR(30)
);

COMMENT ON TABLE dim_customer IS 'Customer dimension — one row per customer with aggregated metrics';
CREATE INDEX idx_dim_customer_segment ON dim_customer (customer_segment);
CREATE INDEX idx_dim_customer_country ON dim_customer (country);

-- =============================================================================
-- DIMENSION: dim_product
-- =============================================================================
CREATE TABLE dim_product (
    stock_code              VARCHAR(20)      PRIMARY KEY,
    description             TEXT,
    avg_unit_price          NUMERIC(12, 4),
    total_quantity_sold     INTEGER,
    total_revenue           NUMERIC(14, 2),
    revenue_rank            INTEGER
);

COMMENT ON TABLE dim_product IS 'Product dimension — one row per stock code with aggregated metrics';
CREATE INDEX idx_dim_product_revenue ON dim_product (total_revenue DESC);

-- =============================================================================
-- FACT TABLE: fact_sales
-- =============================================================================
CREATE TABLE fact_sales (
    sale_id         BIGINT           PRIMARY KEY,
    invoice_no      VARCHAR(20)      NOT NULL,
    stock_code      VARCHAR(20)      NOT NULL REFERENCES dim_product(stock_code),
    customer_id     INTEGER          NOT NULL REFERENCES dim_customer(customer_id),
    date_id         INTEGER          NOT NULL REFERENCES dim_date(date_id),
    region_id       INTEGER          REFERENCES dim_region(region_id),
    quantity        INTEGER          NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(12, 4)   NOT NULL CHECK (unit_price > 0),
    revenue         NUMERIC(14, 2)   NOT NULL CHECK (revenue > 0),
    year_month      VARCHAR(7)
);

COMMENT ON TABLE fact_sales IS 'Fact table — one row per invoice line item';
CREATE INDEX idx_fact_sales_date_id     ON fact_sales (date_id);
CREATE INDEX idx_fact_sales_customer_id ON fact_sales (customer_id);
CREATE INDEX idx_fact_sales_stock_code  ON fact_sales (stock_code);
CREATE INDEX idx_fact_sales_region_id   ON fact_sales (region_id);
CREATE INDEX idx_fact_sales_invoice_no  ON fact_sales (invoice_no);
CREATE INDEX idx_fact_sales_year_month  ON fact_sales (year_month);

-- =============================================================================
-- RFM ANALYSIS TABLE
-- =============================================================================
CREATE TABLE rfm_analysis (
    customer_id     INTEGER          PRIMARY KEY REFERENCES dim_customer(customer_id),
    recency         INTEGER          NOT NULL,  -- days since last purchase
    frequency       INTEGER          NOT NULL,  -- number of unique invoices
    monetary        NUMERIC(14, 2)   NOT NULL,  -- total revenue
    r_score         SMALLINT         NOT NULL CHECK (r_score BETWEEN 1 AND 5),
    f_score         SMALLINT         NOT NULL CHECK (f_score BETWEEN 1 AND 5),
    m_score         SMALLINT         NOT NULL CHECK (m_score BETWEEN 1 AND 5),
    rfm_score       INTEGER          NOT NULL,
    rfm_segment     VARCHAR(30)      NOT NULL
);

COMMENT ON TABLE rfm_analysis IS 'RFM segmentation — quintile-based scoring per customer';
CREATE INDEX idx_rfm_segment ON rfm_analysis (rfm_segment);
