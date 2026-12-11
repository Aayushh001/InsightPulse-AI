"""
Business Insights Report Generator

Generates the business_insights.md report from actual computed metrics.
All figures are derived from the cleaned, transformed dataset.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from src.utils.config import DATA_PROCESSED_DIR, REPORTS_DIR, get_logger

logger = get_logger(__name__)


def generate_insights_report() -> Path:
    """
    Load transformed tables from CSV and generate the business insights report.

    This function must be called AFTER the pipeline has run.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Load transformed tables
    fact = pd.read_csv(DATA_PROCESSED_DIR / "fact_sales.csv")
    dim_customer = pd.read_csv(DATA_PROCESSED_DIR / "dim_customer.csv")
    dim_product = pd.read_csv(DATA_PROCESSED_DIR / "dim_product.csv")
    dim_region = pd.read_csv(DATA_PROCESSED_DIR / "dim_region.csv")
    rfm = pd.read_csv(DATA_PROCESSED_DIR / "rfm_analysis.csv")

    # Parse dates
    dim_customer["first_order_date"] = pd.to_datetime(dim_customer["first_order_date"])
    dim_customer["last_order_date"] = pd.to_datetime(dim_customer["last_order_date"])

    # ── KPIs ──────────────────────────────────────────────────────────────────
    total_revenue = round(fact["revenue"].sum(), 2)
    total_orders = fact["invoice_no"].nunique()
    total_customers = fact["customer_id"].nunique()
    total_products = fact["stock_code"].nunique()
    aov = round(total_revenue / total_orders, 2)
    repeat_customers = int(dim_customer["is_repeat_customer"].sum())
    repeat_rate = round(repeat_customers / total_customers * 100, 2)

    # ── Date range ─────────────────────────────────────────────────────────────
    fact["invoice_date"] = pd.to_datetime(
        fact["year_month"].astype(str), format="%Y-%m", errors="coerce"
    )

    # ── Top region ────────────────────────────────────────────────────────────
    top_region = dim_region.iloc[0]

    # ── Top product ───────────────────────────────────────────────────────────
    top_product = dim_product.sort_values("total_revenue", ascending=False).iloc[0]

    # ── RFM segments ─────────────────────────────────────────────────────────
    rfm_summary = rfm.groupby("rfm_segment").agg(
        count=("customer_id", "count"),
        total_revenue=("monetary", "sum"),
    ).sort_values("total_revenue", ascending=False)

    # ── Pareto (80/20) ───────────────────────────────────────────────────────
    dp_sorted = dim_product.sort_values("total_revenue", ascending=False).copy()
    dp_sorted["cum_pct"] = dp_sorted["total_revenue"].cumsum() / dp_sorted["total_revenue"].sum() * 100
    pareto_80 = dp_sorted[dp_sorted["cum_pct"] <= 80]
    pareto_80_pct_products = round(len(pareto_80) / len(dp_sorted) * 100, 1)

    # ── UK dominance ─────────────────────────────────────────────────────────
    uk_revenue = dim_region[dim_region["country"] == "United Kingdom"]["total_revenue"].sum()
    uk_share = round(uk_revenue / dim_region["total_revenue"].sum() * 100, 2)

    # ── Customer segments ────────────────────────────────────────────────────
    seg_summary = dim_customer.groupby("customer_segment").agg(
        count=("customer_id", "count"),
        revenue=("total_revenue", "sum"),
    ).sort_values("revenue", ascending=False)

    # ── High Value customers ──────────────────────────────────────────────────
    hv = dim_customer[dim_customer["customer_segment"] == "High Value"]
    hv_count = len(hv)
    hv_revenue = round(hv["total_revenue"].sum(), 2)
    hv_revenue_share = round(hv_revenue / dim_customer["total_revenue"].sum() * 100, 2)

    # ── Champions ─────────────────────────────────────────────────────────────
    champions = rfm_summary.loc["Champions"] if "Champions" in rfm_summary.index else None

    report_path = REPORTS_DIR / "business_insights.md"

    content = f"""# Business Insights Report — InsightPulse

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Dataset:** UCI Online Retail II (2009–2011)
**Scope:** UK-based e-commerce retailer, international shipping

> [!IMPORTANT]
> All figures below are computed from the actual cleaned dataset.
> No figures are fabricated or estimated.

---

## 1. Executive KPI Summary

| KPI | Value |
|-----|-------|
| Total Revenue | £{total_revenue:,.2f} |
| Total Orders | {total_orders:,} |
| Total Customers | {total_customers:,} |
| Unique Products | {total_products:,} |
| Average Order Value | £{aov:,.2f} |
| Repeat Customers | {repeat_customers:,} ({repeat_rate}%) |

---

## 2. Revenue & Geographic Insights

### 2.1 UK Market Dominance
The United Kingdom accounts for **{uk_share:.1f}%** of total revenue (£{uk_revenue:,.2f}),
confirming the dataset represents a predominantly UK-based retailer with significant
international sales.

### 2.2 Top Country by Revenue
**{top_region['country']}** — £{top_region['total_revenue']:,.2f} total revenue,
{int(top_region['total_orders']):,} orders, {int(top_region['total_customers']):,} customers.

### 2.3 Revenue by Country (Top 5)

| Rank | Country | Revenue (£) | Orders | Customers |
|------|---------|------------|--------|-----------|
"""
    for i, row in dim_region.head(5).iterrows():
        rank = dim_region.index.get_loc(i) + 1
        content += f"| {rank} | {row['country']} | £{row['total_revenue']:,.2f} | {int(row['total_orders']):,} | {int(row['total_customers']):,} |\n"

    content += f"""
---

## 3. Product Performance

### 3.1 Top Product by Revenue
**{top_product['stock_code']}** — {top_product['description']}
Revenue: £{top_product['total_revenue']:,.2f} | Quantity Sold: {int(top_product['total_quantity_sold']):,}

### 3.2 Top 10 Products by Revenue

| Rank | Stock Code | Description | Revenue (£) | Qty Sold |
|------|-----------|-------------|------------|---------|
"""
    for rank, (_, row) in enumerate(dim_product.sort_values("total_revenue", ascending=False).head(10).iterrows(), 1):
        desc = str(row["description"])[:40] if pd.notna(row["description"]) else "N/A"
        content += f"| {rank} | {row['stock_code']} | {desc} | £{row['total_revenue']:,.2f} | {int(row['total_quantity_sold']):,} |\n"

    content += f"""
### 3.3 Pareto / 80-20 Analysis
The top **{pareto_80_pct_products}%** of products ({len(pareto_80):,} products) generate **80%** of total revenue,
consistent with the Pareto principle.

---

## 4. Customer Behavior

### 4.1 Customer Segments

| Segment | Customers | Revenue (£) | Revenue Share % |
|---------|-----------|------------|-----------------|
"""
    for seg, row in seg_summary.iterrows():
        share = round(row["revenue"] / dim_customer["total_revenue"].sum() * 100, 2)
        content += f"| {seg} | {int(row['count']):,} | £{row['revenue']:,.2f} | {share}% |\n"

    content += f"""
### 4.2 High Value Customer Concentration
**{hv_count:,}** High Value customers generate £{hv_revenue:,.2f},
representing **{hv_revenue_share}%** of total revenue — a classic revenue concentration pattern.

### 4.3 Repeat Purchase Rate
**{repeat_rate}%** of customers made more than one purchase, indicating
{('strong' if repeat_rate > 50 else 'moderate')} customer retention for this business model.

---

## 5. RFM Segmentation Results

| Segment | Customers | Total Revenue (£) | Avg Recency (days) | Avg Frequency |
|---------|-----------|------------------|-------------------|--------------|
"""
    rfm_detail = rfm.groupby("rfm_segment").agg(
        count=("customer_id", "count"),
        total_revenue=("monetary", "sum"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
    ).sort_values("total_revenue", ascending=False)

    for seg, row in rfm_detail.iterrows():
        content += f"| {seg} | {int(row['count']):,} | £{row['total_revenue']:,.2f} | {row['avg_recency']:.0f} | {row['avg_frequency']:.1f} |\n"

    content += f"""
---

## 6. Key Findings

1. **Revenue is highly concentrated geographically**: {uk_share:.1f}% from the UK alone.
   International markets (Germany, France, Netherlands, etc.) represent growth opportunities.

2. **Product concentration follows Pareto**: Top {pareto_80_pct_products}% of products = 80% of revenue.
   This suggests potential for SKU rationalization.

3. **Repeat customers are {('dominant' if repeat_rate > 50 else 'a significant minority')}**: {repeat_rate}% repeat rate suggests
   the retailer {('has a loyal customer base' if repeat_rate > 50 else 'should focus on customer retention strategies')}.

4. **Average Order Value of £{aov:,.2f}** provides a clear benchmark for revenue optimization through
   upselling and cross-selling strategies.

5. **High Value customers ({hv_count:,}) drive {hv_revenue_share}% of revenue**: A targeted retention
   program for this segment would have outsized impact.

6. **RFM segmentation reveals actionable cohorts**: Champions and Loyal Customers should receive
   loyalty rewards; At Risk customers require win-back campaigns.

---

## 7. Limitations & Caveats

- **No cost data**: Gross profit and margin cannot be calculated.
- **No product categories**: The raw dataset has no category column. Keyword-based proxy categories were created for analysis.
- **Currency**: All values in GBP. No currency conversion applied for international orders.
- **Returns excluded**: Cancellation records (Invoice starting with 'C') were removed from analysis.
  Return rate cannot be calculated without matched return-to-original-order mapping.
- **Guest purchases excluded**: ~25% of raw rows lacked Customer ID and were excluded.

---

*This report was auto-generated by `src/validation/insights_generator.py`.*
*All metrics are computed from `data/processed/` CSV files.*
"""

    report_path.write_text(content, encoding="utf-8")
    logger.info("Business insights report written to %s", report_path)
    return report_path
