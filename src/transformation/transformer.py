"""
Transformation Module

Builds star-schema dimension and fact tables from the cleaned transaction data.

Schema:
    dim_customer  — one row per customer
    dim_product   — one row per stock_code
    dim_region    — one row per country
    dim_date      — one row per calendar date
    fact_sales    — one row per line item (invoice_no + stock_code)
"""
from __future__ import annotations

import pandas as pd

from src.utils.config import DATA_PROCESSED_DIR, get_logger

logger = get_logger(__name__)


def build_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a date dimension from all invoice dates.

    Columns:
        date_id, full_date, year, quarter, month, month_name,
        week, day_of_week, day_name, is_weekend
    """
    dates = df["invoice_date"].dt.normalize().drop_duplicates().sort_values()
    dim = pd.DataFrame({"full_date": dates})
    dim["date_id"] = dim["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim["year"] = dim["full_date"].dt.year
    dim["quarter"] = dim["full_date"].dt.quarter
    dim["month"] = dim["full_date"].dt.month
    dim["month_name"] = dim["full_date"].dt.strftime("%B")
    dim["week"] = dim["full_date"].dt.isocalendar().week.astype(int)
    dim["day_of_week"] = dim["full_date"].dt.dayofweek + 1  # 1=Mon
    dim["day_name"] = dim["full_date"].dt.strftime("%A")
    dim["is_weekend"] = dim["day_of_week"].isin([6, 7])
    dim = dim.reset_index(drop=True)
    logger.info("dim_date: %d rows", len(dim))
    return dim


def build_dim_customer(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build customer dimension.

    Columns:
        customer_id, country (first seen), first_order_date, last_order_date,
        total_orders, total_revenue, avg_order_value,
        is_repeat_customer, customer_segment
    """
    grp = (
        df.groupby("customer_id")
        .agg(
            country=("country", "first"),
            first_order_date=("invoice_date", "min"),
            last_order_date=("invoice_date", "max"),
            total_orders=("invoice_no", "nunique"),
            total_revenue=("revenue", "sum"),
        )
        .reset_index()
    )
    grp["avg_order_value"] = (grp["total_revenue"] / grp["total_orders"]).round(2)
    grp["is_repeat_customer"] = grp["total_orders"] > 1

    # Segment thresholds (based on quartiles of total_revenue in this dataset)
    q75 = grp["total_revenue"].quantile(0.75)
    q25 = grp["total_revenue"].quantile(0.25)

    def segment(row: pd.Series) -> str:
        if row["total_orders"] == 1:
            return "New"
        elif row["total_revenue"] >= q75:
            return "High Value"
        elif row["total_revenue"] >= q25:
            return "Returning"
        else:
            return "Low Value"

    grp["customer_segment"] = grp.apply(segment, axis=1)
    grp["total_revenue"] = grp["total_revenue"].round(2)
    logger.info("dim_customer: %d rows", len(grp))
    return grp


def build_dim_product(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build product dimension.

    Columns:
        stock_code, description, avg_unit_price, total_quantity_sold,
        total_revenue, revenue_rank
    """
    grp = (
        df.groupby("stock_code")
        .agg(
            description=("description", lambda s: s.mode().iloc[0] if not s.empty else ""),
            avg_unit_price=("unit_price", "mean"),
            total_quantity_sold=("quantity", "sum"),
            total_revenue=("revenue", "sum"),
        )
        .reset_index()
    )
    grp["avg_unit_price"] = grp["avg_unit_price"].round(4)
    grp["total_revenue"] = grp["total_revenue"].round(2)
    grp["revenue_rank"] = grp["total_revenue"].rank(ascending=False, method="dense").astype(int)
    logger.info("dim_product: %d rows", len(grp))
    return grp


def build_dim_region(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build region dimension from unique country values.

    Columns:
        region_id, country, total_revenue, total_orders, total_customers
    """
    grp = (
        df.groupby("country")
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("invoice_no", "nunique"),
            total_customers=("customer_id", "nunique"),
        )
        .reset_index()
    )
    grp["total_revenue"] = grp["total_revenue"].round(2)
    grp = grp.sort_values("total_revenue", ascending=False).reset_index(drop=True)
    grp.insert(0, "region_id", range(1, len(grp) + 1))
    logger.info("dim_region: %d rows", len(grp))
    return grp


def build_fact_sales(
    df: pd.DataFrame,
    dim_region: pd.DataFrame,
    dim_date: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build the fact_sales table (one row per invoice line item).

    Columns:
        sale_id, invoice_no, stock_code, customer_id, date_id,
        region_id, quantity, unit_price, revenue, year_month
    """
    fact = df[
        ["invoice_no", "stock_code", "customer_id", "invoice_date", "country",
         "quantity", "unit_price", "revenue"]
    ].copy()

    # Join region_id
    region_map = dim_region.set_index("country")["region_id"]
    fact["region_id"] = fact["country"].map(region_map)

    # Join date_id
    fact["full_date"] = fact["invoice_date"].dt.normalize()
    date_map = dim_date.set_index("full_date")["date_id"]
    fact["date_id"] = fact["full_date"].map(date_map)

    fact["year_month"] = fact["invoice_date"].dt.to_period("M").astype(str)
    fact = fact.drop(columns=["country", "invoice_date", "full_date"])

    # Add surrogate key
    fact = fact.reset_index(drop=True)
    fact.insert(0, "sale_id", range(1, len(fact) + 1))

    logger.info("fact_sales: %d rows", len(fact))
    return fact


def build_rfm(df: pd.DataFrame, reference_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """
    Compute RFM (Recency, Frequency, Monetary) scores per customer.

    Scoring methodology:
        - reference_date defaults to max(invoice_date) + 1 day
        - Recency   : days since last purchase  (lower = better, score 5→1)
        - Frequency : number of unique invoices (higher = better, score 1→5)
        - Monetary  : total revenue             (higher = better, score 1→5)
        - Scores use quintile-based binning (equal-frequency buckets)

    Segments are assigned based on combined FM score and R score.
    """
    if reference_date is None:
        reference_date = df["invoice_date"].max() + pd.Timedelta(days=1)

    rfm = (
        df.groupby("customer_id")
        .agg(
            last_purchase=("invoice_date", "max"),
            frequency=("invoice_no", "nunique"),
            monetary=("revenue", "sum"),
        )
        .reset_index()
    )
    rfm["recency"] = (reference_date - rfm["last_purchase"]).dt.days
    rfm["monetary"] = rfm["monetary"].round(2)

    # Quintile scoring (5 = best).
    # duplicates='drop' handles edge cases when a small dataset produces identical bin edges.
    # In practice (1M rows) this never triggers, but it makes the code robust for tests.
    def _safe_qcut(series: pd.Series, labels_asc: list) -> pd.Series:
        """qcut with fallback to cut on duplicate bin edges."""
        try:
            return pd.qcut(series, q=len(labels_asc), labels=labels_asc, duplicates="drop").astype(int)
        except ValueError:
            # Extreme case: all identical values → assign median score
            median_score = labels_asc[len(labels_asc) // 2]
            return pd.Series(median_score, index=series.index, dtype=int)

    rfm["r_score"] = _safe_qcut(rfm["recency"], [5, 4, 3, 2, 1])  # lower recency → higher score
    rfm["f_score"] = _safe_qcut(rfm["frequency"].rank(method="first"), [1, 2, 3, 4, 5])
    rfm["m_score"] = _safe_qcut(rfm["monetary"].rank(method="first"), [1, 2, 3, 4, 5])
    rfm["rfm_score"] = rfm["r_score"] * 100 + rfm["f_score"] * 10 + rfm["m_score"]

    def assign_segment(row: pd.Series) -> str:
        r, f, m = row["r_score"], row["f_score"], row["m_score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        elif r >= 3 and f >= 3:
            return "Loyal Customers"
        elif r >= 3 and f <= 2:
            return "Potential Loyalists"
        elif r <= 2 and f >= 3:
            return "At Risk"
        else:
            return "Lost Customers"

    rfm["rfm_segment"] = rfm.apply(assign_segment, axis=1)
    rfm = rfm.drop(columns=["last_purchase"])
    logger.info("RFM table: %d customers segmented.", len(rfm))
    return rfm


def transform(df: pd.DataFrame, persist: bool = True) -> dict[str, pd.DataFrame]:
    """
    Run the full transformation pipeline.

    Parameters
    ----------
    df:
        Cleaned transaction DataFrame.
    persist:
        If True (default), save all tables to data/processed/ as CSV.
        Set to False in tests to avoid overwriting real processed data.

    Returns
    -------
    Dict mapping table name → DataFrame.
    """
    logger.info("=== Transformation Pipeline ===")
    dim_date = build_dim_date(df)
    dim_customer = build_dim_customer(df)
    dim_product = build_dim_product(df)
    dim_region = build_dim_region(df)
    fact_sales = build_fact_sales(df, dim_region, dim_date)
    rfm = build_rfm(df)

    tables = {
        "dim_date": dim_date,
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_region": dim_region,
        "fact_sales": fact_sales,
        "rfm_analysis": rfm,
    }

    # Persist all transformed tables (only when not in test mode)
    if persist:
        DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        for name, tbl in tables.items():
            path = DATA_PROCESSED_DIR / f"{name}.csv"
            tbl.to_csv(path, index=False)
            logger.info("Saved %s → %s (%d rows)", name, path, len(tbl))

    return tables
