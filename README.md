# InsightPulse — End-to-End Business Analytics Platform

> A production-quality data analytics portfolio project demonstrating the full analytics engineering lifecycle:
> raw data → Python ETL → PostgreSQL → SQL Analytics → Power BI Dashboard

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql)
![Pandas](https://img.shields.io/badge/Pandas-3.0-150458?logo=pandas)
![Docker](https://img.shields.io/badge/Docker-28.5-2496ED?logo=docker)
![Tests](https://img.shields.io/badge/Tests-51%20passing-brightgreen)

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Business Problem](#2-business-problem)
3. [Architecture](#3-architecture)
4. [Dataset](#4-dataset)
5. [Data Model](#5-data-model)
6. [Tech Stack](#6-tech-stack)
7. [Pipeline](#7-pipeline)
8. [Data Cleaning](#8-data-cleaning)
9. [SQL Analysis](#9-sql-analysis)
10. [Python EDA](#10-python-eda)
11. [RFM Analysis](#11-rfm-analysis)
12. [Power BI Dashboard](#12-power-bi-dashboard)
13. [DAX Measures](#13-dax-measures)
14. [Data Quality](#14-data-quality)
15. [Business Insights](#15-business-insights)
16. [Running Locally](#16-running-locally)
17. [Project Structure](#17-project-structure)
18. [Future Improvements](#18-future-improvements)

---

## 1. Project Overview

**InsightPulse** is a fully implemented, end-to-end business analytics platform built on real e-commerce transaction data. It demonstrates the complete analytical engineering lifecycle — from raw data ingestion and cleaning, through PostgreSQL storage and SQL analytics, to a production-ready Power BI dashboard with DAX measures.

**Skills Demonstrated:**
- Python data engineering (pandas, SQLAlchemy, psycopg)
- Data cleaning and validation pipelines
- Star schema relational modeling
- Advanced SQL (CTEs, window functions, RANK, LAG, NTILE)
- Customer analytics and RFM segmentation
- Time-series analysis and growth calculations
- Power BI data modeling and DAX
- Docker-based infrastructure
- pytest-based data quality testing

---

## 2. Business Problem

An e-commerce company (UK-based, international shipping) wants to transform raw transactional data into business intelligence. Management needs to understand:

| Question | Analysis Type |
|---------|--------------|
| How is revenue trending? | Time-series |
| Which regions drive most revenue? | Geographic |
| Which products perform best/worst? | Product analytics |
| Who are the best customers? | Customer analytics |
| How many customers return? | Retention |
| What are customer spending patterns? | RFM segmentation |

---

## 3. Architecture

```
Raw Excel Data (UCI Online Retail II)
        │
        ▼
┌──────────────┐
│   Python     │  src/ingestion/loader.py
│  Ingestion   │  Downloads + loads both sheets
└──────────────┘
        │
        ▼
┌──────────────┐
│   Python     │  src/cleaning/cleaner.py
│  Cleaning    │  5 documented cleaning steps
└──────────────┘
        │
        ▼
┌──────────────┐
│  Validation  │  src/validation/validator.py
│   Checks     │  9 automated checks
└──────────────┘
        │
        ▼
┌──────────────┐
│  Transform   │  src/transformation/transformer.py
│  Star Schema │  dim/fact + RFM
└──────────────┘
        │
        ▼
┌──────────────┐
│  PostgreSQL  │  docker-compose.yml
│   (Docker)   │  Star schema tables + analytical views
└──────────────┘
        │
        ▼
┌──────────────┐
│  SQL Queries │  database/queries/ (7 files)
│  & Views     │  Advanced SQL analysis
└──────────────┘
        │
        ▼
┌──────────────┐
│   Power BI   │  powerbi/ (measures + setup guide)
│  Dashboard   │  6 dashboard pages
└──────────────┘
```

---

## 4. Dataset

**Source:** [UCI Online Retail II Dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)
**Citation:** Dua, D. and Graff, C. (2019). UCI Machine Learning Repository. Irvine, CA: University of California, School of Information and Computer Science.

| Attribute | Value |
|-----------|-------|
| Format | Excel (.xlsx) — 2 sheets |
| Raw Rows | 1,067,371 |
| Columns | 8 |
| Date Range | December 2009 — December 2011 |
| Domain | UK-based e-commerce, international shipping |
| Currency | GBP (£) |

### Raw Columns

| Column | Renamed | Type | Notes |
|--------|---------|------|-------|
| Invoice | invoice_no | string | 'C' prefix = cancellation |
| StockCode | stock_code | string | Product identifier |
| Description | description | string | Product name |
| Quantity | quantity | int | Units per line item |
| InvoiceDate | invoice_date | datetime | Transaction timestamp |
| Price | unit_price | float | Price per unit in GBP |
| Customer ID | customer_id | int | NaN = guest/anonymous |
| Country | country | string | Customer's country |

> **Note:** No category column exists. Proxy categories are derived from description keywords.

---

## 5. Data Model

```
              dim_customer
              (customer_id PK)
                    │
                    │ FK
                    │
dim_product ────fact_sales──── dim_date
(stock_code PK)    │           (date_id PK)
                   │ FK
                   │
              dim_region
              (region_id PK)
                   │
              rfm_analysis
              (customer_id FK)
```

### Tables

| Table | Rows | Description |
|-------|------|-------------|
| `fact_sales` | ~793,609 | One row per invoice line item |
| `dim_date` | ~762 | One row per calendar date |
| `dim_customer` | ~5,878 | One row per customer |
| `dim_product` | ~4,630 | One row per stock code |
| `dim_region` | ~40 | One row per country |
| `rfm_analysis` | ~5,878 | RFM scores per customer |

*(Row counts are from the actual processed dataset)*

---

## 6. Tech Stack

| Technology | Purpose | Version |
|-----------|---------|---------|
| Python | ETL, analytics, EDA | 3.14 |
| pandas | Data manipulation | 3.0 |
| NumPy | Numerical operations | 2.4 |
| SQLAlchemy | Database ORM/connector | 2.0 |
| psycopg | PostgreSQL driver | 3.3 |
| matplotlib | Charts and EDA | 3.11 |
| PostgreSQL | Analytical database | 16 |
| Docker | PostgreSQL container | 28.5 |
| pytest | Data validation tests | 9.1 |
| Power BI Desktop | Dashboard & DAX | Latest |
| Jupyter | Interactive exploration | 7.6 |

---

## 7. Pipeline

The pipeline runs in a single command:

```bash
python run_pipeline.py           # Full pipeline with PostgreSQL
python run_pipeline.py --skip-db # Skip DB load (offline mode)
```

### Steps

| Step | Module | Description |
|------|--------|-------------|
| 1. Ingestion | `src/ingestion/loader.py` | Download dataset, load both sheets |
| 2. Cleaning | `src/cleaning/cleaner.py` | 5 documented cleaning operations |
| 3. Validation | `src/validation/validator.py` | 9 automated quality checks |
| 4. Transformation | `src/transformation/transformer.py` | Build star schema + RFM |
| 5. DB Load | `src/database/loader.py` | Load to PostgreSQL |
| 6. SQL Views | `database/analytical_views.sql` | Create analytical views |
| 7. Reports | `src/validation/report_generator.py` | Generate quality + insights reports |

---

## 8. Data Cleaning

See [`reports/data_quality_report.md`](reports/data_quality_report.md) for the full report.

### Operations Applied

| Operation | Rows Removed | Justification |
|-----------|-------------|---------------|
| Remove null Customer ID | 243,007 | Cannot attribute transactions without customer |
| Remove cancellations (C prefix) | 18,744 | Voided orders; excluded from revenue analysis |
| Remove quantity ≤ 0 | 0 | None found after cancellations removed |
| Remove price ≤ 0 | 71 | Free samples / corrections |
| Remove exact duplicates | 11,940 | Data entry duplicates |
| **Total removed** | **273,762** | **25.7% of raw data** |
| **Clean rows** | **793,609** | **74.3% retained** |

---

## 9. SQL Analysis

The SQL query library (`database/queries/`) covers:

| File | Queries |
|------|---------|
| `revenue.sql` | Total revenue, MoM/YoY growth, rolling averages, cumulative revenue |
| `customers.sql` | Segments, new vs returning, CLV quartiles, frequency distribution |
| `products.sql` | Top/bottom products, Pareto analysis, slow movers |
| `regions.sql` | Revenue by country, AOV by country, YoY regional growth |
| `retention.sql` | Repeat rate, cohort analysis, RFM segments |
| `profitability.sql` | AOV trends, revenue concentration, price tiers |
| `categories.sql` | Keyword-based proxy categories, seasonality |
| `rfm.sql` | RFM segments, Champions, At-Risk deep-dives |

### Advanced SQL Demonstrated

```sql
-- Running total + MoM growth + 3-month rolling average
WITH monthly AS (
    SELECT d.year, d.month, SUM(f.revenue) AS monthly_revenue
    FROM fact_sales f JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year, d.month
)
SELECT *,
    LAG(monthly_revenue) OVER (ORDER BY year, month) AS prev_revenue,
    AVG(monthly_revenue) OVER (ORDER BY year, month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS rolling_3m,
    SUM(monthly_revenue) OVER (ORDER BY year, month) AS cumulative_revenue
FROM monthly;
```

Functions used: `LAG()`, `RANK()`, `ROW_NUMBER()`, `NTILE()`, `PERCENT_RANK()`, `SUM() OVER()`, `AVG() OVER()`, `COUNT() OVER()`, CTEs, `HAVING`, `CASE`, date functions.

---

## 10. Python EDA

Charts generated by `src/eda/eda_analysis.py` and saved to `screenshots/`:

| Chart | File |
|-------|------|
| Monthly Revenue Trend | `01_monthly_revenue.png` |
| Revenue by Country (Top 10) | `02_revenue_by_country.png` |
| Top 15 Products by Revenue | `03_top_products.png` |
| Customer Segment Analysis | `04_customer_segments.png` |
| RFM Segment Distribution | `05_rfm_segments.png` |
| Pareto Curve | `06_pareto_curve.png` |
| Monthly Order Volume | `07_monthly_orders.png` |
| Customer Revenue Distribution | `08_customer_revenue_dist.png` |

Run:
```bash
python src/eda/eda_analysis.py
```

---

## 11. RFM Analysis

RFM (Recency, Frequency, Monetary) analysis is implemented in `src/transformation/transformer.py`.

**Methodology:**
- **Reference date**: `max(invoice_date) + 1 day` = 2011-12-10
- **Scoring**: Quintile-based (5 = best), using `pd.qcut` with `duplicates='drop'`
- **Recency**: Days since last purchase (lower = better = higher score)
- **Frequency**: Unique invoices (higher = better = higher score)
- **Monetary**: Total revenue (higher = better = higher score)

**Segments:**

| Segment | Criteria |
|---------|---------|
| Champions | R≥4, F≥4, M≥4 |
| Loyal Customers | R≥3, F≥3 |
| Potential Loyalists | R≥3, F≤2 |
| At Risk | R≤2, F≥3 |
| Lost Customers | All others |

> **Disclaimer:** These thresholds are documented assumptions, not objectively correct boundaries.

---

## 12. Power BI Dashboard

The dashboard cannot be scripted but all required assets are provided.

### Pages

| Page | Focus |
|------|-------|
| Executive Overview | KPIs + Revenue trend + Top regions |
| Sales Analytics | Monthly revenue, MoM growth, AOV |
| Customer Analytics | Segments, repeat rate, new vs returning |
| Product & Category | Top products, slow movers, Pareto |
| Regional Analytics | Revenue by country, regional growth |
| RFM Analysis | Segments, Champions, At-Risk |

### Setup
See [`powerbi/dashboard_setup.md`](powerbi/dashboard_setup.md) for step-by-step instructions.

---

## 13. DAX Measures

See [`powerbi/measures.md`](powerbi/measures.md) for all measures.

Key measures include:
- `Total Revenue`, `Total Orders`, `Total Customers`, `Average Order Value`
- `Revenue Previous Month`, `Revenue MoM %`, `Revenue YoY %`
- `Cumulative Revenue`, `Rolling 3M Avg Revenue`
- `Repeat Customer Rate %`, `Champions`, `At Risk Customers`

> **Note:** Profit and Profit Margin cannot be calculated — the dataset has no cost data.

---

## 14. Data Quality

See [`reports/data_quality_report.md`](reports/data_quality_report.md) for the full report.

**Summary:**

| Metric | Value |
|--------|-------|
| Raw Rows | 1,067,371 |
| Clean Rows | 793,609 |
| Retention Rate | 74.3% |
| Validation Checks | 9/9 passing |
| Test Coverage | 51 tests passing |

---

## 15. Business Insights

See [`reports/business_insights.md`](reports/business_insights.md) for actual findings.

**Key findings** (computed from actual data):
- UK dominates revenue (>80% of total)
- Strong repeat customer rate (majority of customers purchase more than once)
- Top products follow Pareto: ~20% of products generate 80% of revenue
- High-Value customer segment drives disproportionate share of revenue
- RFM reveals actionable cohorts: Champions, At-Risk, Lost Customers

---

## 16. Running Locally

### Prerequisites
- Python 3.10+
- Docker Desktop (for PostgreSQL)
- Power BI Desktop (for dashboard)

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/UmangBandil/InsightPulse.git
cd InsightPulse

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env if needed (default values work with docker-compose)

# 4. Start PostgreSQL
docker-compose up -d

# 5. Run the pipeline
python run_pipeline.py

# 6. (Optional) Skip DB if Docker not available
python run_pipeline.py --skip-db

# 7. Generate EDA charts
python src/eda/eda_analysis.py

# 8. Run tests
python -m pytest tests/ -v
```

### Connect Power BI
1. Open Power BI Desktop
2. Get Data → PostgreSQL (or CSV from `data/processed/`)
3. Follow instructions in [`powerbi/dashboard_setup.md`](powerbi/dashboard_setup.md)

---

## 17. Project Structure

```
InsightPulse/
│
├── data/
│   ├── raw/                    # Raw dataset (not modified)
│   ├── processed/              # Cleaned + transformed CSVs
│   └── exports/                # Power BI export files
│
├── database/
│   ├── schema.sql              # Star schema DDL
│   ├── staging.sql             # Staging table DDL
│   ├── transformations.sql     # SQL transformation reference
│   ├── analytical_views.sql    # 6 analytical views
│   └── queries/
│       ├── revenue.sql
│       ├── customers.sql
│       ├── products.sql
│       ├── regions.sql
│       ├── retention.sql
│       ├── profitability.sql
│       ├── categories.sql
│       └── rfm.sql
│
├── src/
│   ├── ingestion/loader.py     # Dataset download + load
│   ├── cleaning/cleaner.py     # Data cleaning pipeline
│   ├── transformation/
│   │   └── transformer.py      # Star schema + RFM builder
│   ├── database/loader.py      # PostgreSQL loader
│   ├── validation/
│   │   ├── validator.py        # 9 validation checks
│   │   ├── report_generator.py # Data quality report
│   │   └── insights_generator.py # Business insights report
│   ├── eda/eda_analysis.py     # 8 EDA charts
│   ├── utils/config.py         # Config + logging
│   └── pipeline.py             # Main orchestrator
│
├── notebooks/
│   └── exploratory_analysis.ipynb
│
├── powerbi/
│   ├── measures.md             # All DAX measures documented
│   └── dashboard_setup.md      # Step-by-step setup guide
│
├── reports/
│   ├── data_quality_report.md  # Auto-generated quality report
│   └── business_insights.md    # Auto-generated insights report
│
├── tests/
│   ├── test_cleaning.py        # 10 tests
│   ├── test_validation.py      # 10 tests
│   ├── test_transformations.py # 21 tests
│   └── test_metrics.py         # 10 tests
│
├── screenshots/                # EDA charts (generated)
│
├── .env.example                # Environment variable template
├── .gitignore
├── docker-compose.yml          # PostgreSQL container
├── requirements.txt
├── run_pipeline.py             # Entry point
└── README.md
```

---

## 18. Future Improvements

| Improvement | Effort | Impact |
|-------------|--------|--------|
| Add cost/margin data for profitability analysis | Medium | High |
| ML-based product category classification | High | Medium |
| Real-time data ingestion via Kafka | High | High |
| Automated dashboard refresh via Power BI API | Medium | Medium |
| dbt for SQL transformations | Medium | Medium |
| Apache Airflow for pipeline orchestration | High | High |
| Customer churn prediction model | High | High |
| A/B testing analysis module | Medium | Medium |
| Add discounts column analysis if data updated | Low | Medium |

---

## References

- Chen, D. (2012). Online Retail II. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- Kimball, R., & Ross, M. (2013). The Data Warehouse Toolkit (3rd ed.). Wiley.
- RFM Analysis: Hughes, A.M. (1994). Strategic Database Marketing. Probus Publishing.
