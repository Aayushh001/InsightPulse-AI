# InsightPulse — Power BI Dashboard Setup Guide

This document describes the Power BI dashboard structure and provides step-by-step
instructions to connect to the data and build the visuals.

## Data Source

After running the pipeline, connect Power BI to either:
1. **PostgreSQL** (if Docker is running): Use the star schema tables directly
2. **CSV files** (offline): Use files in `data/processed/`

### PostgreSQL Connection
- Server: `localhost:5432`
- Database: `insightpulse`
- Tables: `fact_sales`, `dim_date`, `dim_customer`, `dim_product`, `dim_region`, `rfm_analysis`

### CSV File Connection (Offline)
Import these files from `data/processed/`:
- `fact_sales.csv`
- `dim_date.csv`
- `dim_customer.csv`
- `dim_product.csv`
- `dim_region.csv`
- `rfm_analysis.csv`

---

## Data Model (Star Schema)

```
                dim_customer
                     |
                     | customer_id
                     |
dim_product ----fact_sales---- dim_date
 stock_code  |           date_id
             | region_id
             |
          dim_region
```

### Relationships to Create in Power BI

| From (Many) | To (One) | Column | Direction |
|------------|----------|--------|-----------|
| fact_sales | dim_date | date_id | Single |
| fact_sales | dim_customer | customer_id | Single |
| fact_sales | dim_product | stock_code | Single |
| fact_sales | dim_region | region_id | Single |
| rfm_analysis | dim_customer | customer_id | Single |

> Mark `dim_date[full_date]` as the Date Table.

---

## Dashboard Pages

### Page 1: Executive Overview
- **KPI Cards**: Total Revenue, Total Orders, Total Customers, AOV, Repeat Customer Rate
- **Line Chart**: Monthly Revenue Trend (x=year_month, y=revenue)
- **Bar Chart**: Revenue by Country (Top 10)
- **Table**: Top 10 Products by Revenue

### Page 2: Sales Analytics
- **Line Chart**: Monthly Revenue with MoM % growth
- **Bar Chart**: Monthly Order Volume
- **Scatter**: AOV vs Order Count by Month
- **Bar Chart**: Revenue by Year and Quarter

### Page 3: Customer Analytics
- **KPI Cards**: Total Customers, Repeat Rate %, New Customers
- **Donut**: Customer Segment Distribution (count)
- **Bar**: Revenue by Customer Segment
- **Matrix/Table**: Top 20 Customers

### Page 4: Product & Category
- **Bar**: Top 20 Products by Revenue
- **Funnel/Bar**: Revenue Concentration (Pareto groups)
- **Scatter**: Quantity vs Revenue by Product
- **Table**: Slow-moving products

### Page 5: Regional Analytics
- **Map / Bar**: Revenue by Country
- **Bar**: Orders by Country
- **KPI**: UK Revenue Share %
- **Line**: Monthly Revenue by Top 3 Countries

### Page 6: RFM Analysis
- **Bar**: RFM Segment customer count + revenue
- **Matrix**: RFM Score distribution (r_score × f_score)
- **Table**: Champions segment customers
- **KPI**: At-Risk customer count

---

## Slicers (Filters)

Add these slicers on all pages using a bookmark panel:

| Slicer Label | Table.Column |
|-------------|-------------|
| Date Range | dim_date.full_date |
| Year | dim_date.year |
| Country | dim_region.country |
| Customer Segment | dim_customer.customer_segment |
| RFM Segment | rfm_analysis.rfm_segment |

---

## DAX Measures

See [`measures.md`](./measures.md) for the complete list of DAX measures.
Create a hidden `_Measures` table and add all measures there.

---

## Design Guidelines

- **Theme**: Dark background (#1a1a2e), accent red (#e94560)
- **Font**: Segoe UI / Arial
- **KPI cards**: Use conditional formatting (green = above avg, red = below)
- **Tooltips**: Add rich tooltips with detailed breakdowns
- **Navigation**: Use button-based page navigation
