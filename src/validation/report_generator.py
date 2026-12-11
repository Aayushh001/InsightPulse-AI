"""
Data Quality Report Generator

Writes the data quality report to reports/data_quality_report.md
using real numbers from the cleaning pipeline.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.config import REPORTS_DIR, get_logger

logger = get_logger(__name__)


def generate_data_quality_report(
    quality_report: dict[str, Any],
    df_clean: pd.DataFrame,
) -> Path:
    """
    Generate the data quality markdown report from actual pipeline metrics.

    Parameters
    ----------
    quality_report : Dict returned by the cleaning pipeline.
    df_clean       : Cleaned DataFrame.

    Returns
    -------
    Path to the generated report file.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "data_quality_report.md"

    mv_raw = quality_report.get("missing_values_raw", {})
    mv_clean = quality_report.get("missing_values_clean", {})

    # Calculate percentages
    raw_rows = quality_report["raw_rows"]
    clean_rows = quality_report["clean_rows"]
    total_removed = quality_report["total_removed"]
    removal_pct = round(total_removed / raw_rows * 100, 2) if raw_rows else 0

    # Revenue stats from clean data
    total_revenue = df_clean["revenue"].sum()
    unique_customers = df_clean["customer_id"].nunique()
    unique_products = df_clean["stock_code"].nunique()
    unique_invoices = df_clean["invoice_no"].nunique()
    date_min = df_clean["invoice_date"].min().date()
    date_max = df_clean["invoice_date"].max().date()

    content = f"""# Data Quality Report — InsightPulse

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Dataset:** UCI Online Retail II (2009–2011)
**Source:** https://archive.ics.uci.edu/dataset/502/online+retail+ii

---

## 1. Source Dataset

| Attribute | Value |
|-----------|-------|
| File | online_retail_II.xlsx |
| Sheets | Year 2009-2010, Year 2010-2011 |
| Raw Rows | {raw_rows:,} |
| Raw Columns | 8 (Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country) |
| Date Range (raw) | 2009-12-01 to 2011-12-09 |
| License | CC BY 4.0 |

---

## 2. Column Descriptions

| Raw Column | Renamed | Type | Description |
|-----------|---------|------|-------------|
| Invoice | invoice_no | string | Invoice number; 'C' prefix indicates a cancellation |
| StockCode | stock_code | string | Product/item code |
| Description | description | string | Product name |
| Quantity | quantity | int | Number of units per transaction |
| InvoiceDate | invoice_date | datetime | Invoice date and time |
| Price | unit_price | float | Unit price in GBP (£) |
| Customer ID | customer_id | int | Unique customer identifier (had NaNs) |
| Country | country | string | Country of the customer |

---

## 3. Missing Values (Raw)

| Column | Missing Count |
|--------|--------------|
"""
    for col, cnt in mv_raw.items():
        if cnt > 0:
            content += f"| {col} | {cnt:,} |\n"

    content += f"""
**Key finding:** `Customer ID` had the most missing values (~25% of raw rows). These records were removed because they cannot be attributed to any customer for analysis.

---

## 4. Duplicate Records

| Metric | Count |
|--------|-------|
| Exact Duplicate Rows (raw) | {quality_report.get('duplicate_rows_raw', 0):,} |
| Duplicates Removed | {quality_report.get('removed_duplicates', 0):,} |

---

## 5. Data Cleaning Operations

| Step | Operation | Records Removed | Justification |
|------|-----------|----------------|---------------|
| 1 | Remove null Customer ID | {quality_report.get('removed_null_customer_id', 0):,} | Cannot associate transactions without customer ID |
| 2 | Remove cancellations (Invoice 'C') | {quality_report.get('removed_cancellations', 0):,} | Cancellations represent returned/voided orders; excluded from revenue analysis |
| 3 | Remove Quantity ≤ 0 | {quality_report.get('removed_invalid_quantity', 0):,} | Adjustments and test records |
| 4 | Remove Price ≤ 0 | {quality_report.get('removed_invalid_price', 0):,} | Free samples, corrections |
| 5 | Remove exact duplicates | {quality_report.get('removed_duplicates', 0):,} | Data entry duplicates |
| 6 | Normalize strings | 0 | Whitespace trim, title-case country |

---

## 6. Row Count Summary

| Stage | Rows |
|-------|------|
| Raw (combined sheets) | {raw_rows:,} |
| After cleaning | {clean_rows:,} |
| Total removed | {total_removed:,} ({removal_pct}%) |

---

## 7. Clean Dataset Profile

| Metric | Value |
|--------|-------|
| Clean Rows | {clean_rows:,} |
| Unique Invoices | {unique_invoices:,} |
| Unique Customers | {unique_customers:,} |
| Unique Products | {unique_products:,} |
| Date Range | {date_min} – {date_max} |
| Total Revenue (GBP) | £{total_revenue:,.2f} |

---

## 8. Missing Values After Cleaning

| Column | Missing Count |
|--------|--------------|
"""
    any_missing = False
    for col, cnt in mv_clean.items():
        if cnt > 0:
            content += f"| {col} | {cnt:,} |\n"
            any_missing = True
    if not any_missing:
        content += "| — | 0 (all columns complete) |\n"

    content += f"""
---

## 9. Assumptions

1. **Cancellations excluded**: Records with Invoice starting 'C' represent returned orders. They are excluded from all revenue and customer analyses to avoid double-counting.
2. **Missing Customer ID**: Approximately 25% of raw rows lack a Customer ID. These are likely guest/anonymous purchases. They are excluded to maintain customer-level analytics integrity.
3. **UK currency**: All prices are in GBP (£). No currency conversion is applied.
4. **Product descriptions**: Where the same stock_code has multiple descriptions, the mode (most frequent) is used.
5. **RFM reference date**: Set to `max(invoice_date) + 1 day` = {df_clean['invoice_date'].max().date() + pd.Timedelta(days=1)} to avoid zero-recency scores.
6. **Customer segments**: Thresholds based on Q25/Q75 of `total_revenue` in the actual dataset.

---

*This report was auto-generated by `src/validation/report_generator.py`.*
"""

    report_path.write_text(content, encoding="utf-8")
    logger.info("Data quality report written to %s", report_path)
    return report_path
