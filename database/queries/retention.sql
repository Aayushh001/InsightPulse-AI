-- =============================================================================
-- Customer Retention Queries
-- =============================================================================

-- Q1: Overall Repeat Purchase Rate
SELECT
    COUNT(DISTINCT customer_id)                                AS total_customers,
    COUNT(DISTINCT CASE WHEN is_repeat_customer THEN customer_id END) AS repeat_customers,
    COUNT(DISTINCT CASE WHEN NOT is_repeat_customer THEN customer_id END) AS one_time_customers,
    ROUND(
        COUNT(DISTINCT CASE WHEN is_repeat_customer THEN customer_id END)::NUMERIC
        / COUNT(DISTINCT customer_id) * 100,
        2
    ) AS repeat_rate_pct
FROM dim_customer;

-- Q2: RFM Segment Distribution
SELECT
    rfm_segment,
    COUNT(*)                          AS customer_count,
    ROUND(SUM(monetary), 2)           AS segment_revenue,
    ROUND(AVG(recency), 1)            AS avg_recency_days,
    ROUND(AVG(frequency), 2)          AS avg_frequency,
    ROUND(AVG(monetary), 2)           AS avg_monetary,
    ROUND(COUNT(*)::NUMERIC / SUM(COUNT(*)) OVER () * 100, 2) AS pct_of_customers
FROM rfm_analysis
GROUP BY rfm_segment
ORDER BY segment_revenue DESC;

-- Q3: Cohort Retention (Month 0 = Acquisition Month)
WITH first_purchase AS (
    SELECT customer_id, MIN(invoice_date) AS first_date
    FROM stg_transactions
    GROUP BY customer_id
),
cohort_base AS (
    SELECT
        fp.customer_id,
        DATE_TRUNC('month', fp.first_date)          AS cohort_month,
        DATE_TRUNC('month', st.invoice_date)        AS activity_month
    FROM stg_transactions st
    JOIN first_purchase fp ON st.customer_id = fp.customer_id
    GROUP BY fp.customer_id, DATE_TRUNC('month', fp.first_date), DATE_TRUNC('month', st.invoice_date)
),
cohort_size AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_customers
    FROM cohort_base
    WHERE cohort_month = activity_month
    GROUP BY cohort_month
)
SELECT
    cb.cohort_month,
    EXTRACT(EPOCH FROM (cb.activity_month - cb.cohort_month)) / (30 * 24 * 3600) AS months_since_acq,
    COUNT(DISTINCT cb.customer_id)    AS active_customers,
    cs.cohort_customers,
    ROUND(COUNT(DISTINCT cb.customer_id)::NUMERIC / cs.cohort_customers * 100, 2) AS retention_rate_pct
FROM cohort_base cb
JOIN cohort_size cs ON cb.cohort_month = cs.cohort_month
GROUP BY cb.cohort_month, cb.activity_month, cs.cohort_customers
ORDER BY cb.cohort_month, months_since_acq;

-- Q4: Customers Active in Both Years (Multi-Year Retention)
SELECT
    COUNT(DISTINCT CASE WHEN yr_2010 AND yr_2011 THEN customer_id END) AS retained_2010_to_2011,
    COUNT(DISTINCT CASE WHEN yr_2009 AND yr_2010 THEN customer_id END) AS retained_2009_to_2010,
    COUNT(DISTINCT customer_id) AS total_customers
FROM (
    SELECT
        customer_id,
        BOOL_OR(EXTRACT(YEAR FROM first_order_date) = 2009 OR EXTRACT(YEAR FROM last_order_date) >= 2009) AS yr_2009,
        BOOL_OR(EXTRACT(YEAR FROM first_order_date) <= 2010 AND EXTRACT(YEAR FROM last_order_date) >= 2010) AS yr_2010,
        BOOL_OR(EXTRACT(YEAR FROM last_order_date) >= 2011) AS yr_2011
    FROM dim_customer
    GROUP BY customer_id
) sub;

-- Q5: Days Between Orders Distribution (Purchase Frequency)
WITH order_dates AS (
    SELECT
        customer_id,
        invoice_no,
        MIN(invoice_date) AS order_date
    FROM stg_transactions
    GROUP BY customer_id, invoice_no
),
consecutive AS (
    SELECT
        customer_id,
        order_date,
        LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev_order_date
    FROM order_dates
)
SELECT
    CASE
        WHEN order_date - prev_order_date <= 7   THEN '0-7 days'
        WHEN order_date - prev_order_date <= 30  THEN '8-30 days'
        WHEN order_date - prev_order_date <= 90  THEN '31-90 days'
        WHEN order_date - prev_order_date <= 180 THEN '91-180 days'
        ELSE '180+ days'
    END AS days_between_orders,
    COUNT(*) AS frequency
FROM consecutive
WHERE prev_order_date IS NOT NULL
GROUP BY 1
ORDER BY MIN(order_date - prev_order_date);
