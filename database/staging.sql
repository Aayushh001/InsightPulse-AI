-- =============================================================================
-- InsightPulse — Staging SQL
-- =============================================================================
-- This script handles the staging layer DDL.
-- The actual data load is done via Python (pandas to_sql).
-- This file documents the staging structure for reference and manual execution.
-- =============================================================================

-- Create the staging table (also defined in schema.sql for completeness)
-- Drop and recreate for a fresh load
DROP TABLE IF EXISTS stg_transactions;

CREATE TABLE stg_transactions (
    stg_id          BIGSERIAL PRIMARY KEY,
    invoice_no      VARCHAR(20)    NOT NULL,
    stock_code      VARCHAR(20)    NOT NULL,
    description     TEXT,
    quantity        INTEGER        NOT NULL,
    invoice_date    TIMESTAMP      NOT NULL,
    unit_price      NUMERIC(12,4)  NOT NULL,
    customer_id     INTEGER        NOT NULL,
    country         VARCHAR(100)   NOT NULL,
    revenue         NUMERIC(14,2)  NOT NULL,
    year_month      VARCHAR(7),
    source_sheet    VARCHAR(50),
    loaded_at       TIMESTAMP      DEFAULT CURRENT_TIMESTAMP
);

-- Basic data quality checks after load (run manually to inspect)
-- Q: Total rows
-- SELECT COUNT(*) FROM stg_transactions;

-- Q: Missing values
-- SELECT
--     COUNT(*) FILTER (WHERE invoice_no IS NULL)    AS null_invoice,
--     COUNT(*) FILTER (WHERE stock_code IS NULL)    AS null_stock_code,
--     COUNT(*) FILTER (WHERE customer_id IS NULL)   AS null_customer,
--     COUNT(*) FILTER (WHERE quantity <= 0)         AS invalid_qty,
--     COUNT(*) FILTER (WHERE unit_price <= 0)       AS invalid_price
-- FROM stg_transactions;

-- Q: Date range
-- SELECT MIN(invoice_date), MAX(invoice_date) FROM stg_transactions;
