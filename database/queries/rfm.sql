-- =============================================================================
-- RFM Analysis Queries
-- =============================================================================

-- Q1: RFM Segment Summary
SELECT
    rfm_segment,
    COUNT(*)                          AS customer_count,
    ROUND(AVG(recency), 1)            AS avg_recency_days,
    ROUND(AVG(frequency), 2)          AS avg_frequency,
    ROUND(AVG(monetary), 2)           AS avg_monetary,
    ROUND(SUM(monetary), 2)           AS total_monetary,
    ROUND(MIN(recency), 0)            AS min_recency,
    ROUND(MAX(recency), 0)            AS max_recency
FROM rfm_analysis
GROUP BY rfm_segment
ORDER BY avg_monetary DESC;

-- Q2: Score Distribution
SELECT
    r_score,
    f_score,
    m_score,
    COUNT(*) AS customer_count
FROM rfm_analysis
GROUP BY r_score, f_score, m_score
ORDER BY r_score DESC, f_score DESC, m_score DESC;

-- Q3: Champions Deep-Dive
SELECT
    r.customer_id,
    c.country,
    r.recency,
    r.frequency,
    ROUND(r.monetary, 2) AS monetary,
    r.r_score,
    r.f_score,
    r.m_score,
    r.rfm_score
FROM rfm_analysis r
JOIN dim_customer c ON r.customer_id = c.customer_id
WHERE r.rfm_segment = 'Champions'
ORDER BY r.monetary DESC
LIMIT 20;

-- Q4: At-Risk Customers (were high value, now inactive)
SELECT
    r.customer_id,
    c.total_revenue,
    c.total_orders,
    r.recency,
    r.frequency,
    ROUND(r.monetary, 2) AS monetary,
    r.rfm_segment
FROM rfm_analysis r
JOIN dim_customer c ON r.customer_id = c.customer_id
WHERE r.rfm_segment = 'At Risk'
ORDER BY r.monetary DESC
LIMIT 20;

-- Q5: RFM Score Decile Analysis
SELECT
    NTILE(10) OVER (ORDER BY rfm_score DESC) AS rfm_decile,
    COUNT(*)                                  AS customer_count,
    ROUND(AVG(monetary), 2)                   AS avg_monetary,
    ROUND(SUM(monetary), 2)                   AS total_monetary,
    ROUND(AVG(frequency), 2)                  AS avg_frequency,
    ROUND(AVG(recency), 1)                    AS avg_recency
FROM rfm_analysis
GROUP BY rfm_decile
ORDER BY rfm_decile;
