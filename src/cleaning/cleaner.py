"""
Data Cleaning Module

Applies data quality operations to the raw Online Retail II dataset.
Only transformations justified by actual data issues are applied.

Operations performed (in order):
1.  Rename columns to snake_case for consistency
2.  Parse InvoiceDate to datetime
3.  Remove records with null Customer ID (unidentifiable transactions)
4.  Remove cancellation records (Invoice starting with 'C')
5.  Remove rows with Quantity <= 0
6.  Remove rows with Price <= 0
7.  Remove duplicate rows (exact duplicates)
8.  Strip and normalize Description/Country strings
9.  Cast Customer ID to integer
10. Add revenue column (Quantity × Price)
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.utils.config import DATA_PROCESSED_DIR, get_logger

logger = get_logger(__name__)


# ── Column Rename Map ──────────────────────────────────────────────────────────
RENAME_MAP = {
    "Invoice": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "unit_price",
    "Customer ID": "customer_id",
    "Country": "country",
    "source_sheet": "source_sheet",
}


def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename raw columns to snake_case."""
    return df.rename(columns=RENAME_MAP)


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Parse invoice_date column to datetime."""
    df = df.copy()
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    invalid = df["invoice_date"].isna().sum()
    if invalid:
        logger.warning("  %d rows with unparseable invoice_date dropped.", invalid)
        df = df[df["invoice_date"].notna()].copy()
    return df


def remove_cancellations(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove cancellation transactions (invoice_no starting with 'C').

    Returns the cleaned DataFrame and the count of removed rows.
    """
    mask = df["invoice_no"].astype(str).str.startswith("C")
    n = mask.sum()
    logger.info("  Removing %d cancellation rows (Invoice starts with 'C').", n)
    return df[~mask].copy(), n


def remove_null_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove rows with null Customer ID."""
    mask = df["customer_id"].isna()
    n = int(mask.sum())
    logger.info("  Removing %d rows with null Customer ID.", n)
    return df[~mask].copy(), n


def remove_invalid_quantities(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove rows where quantity <= 0."""
    mask = df["quantity"] <= 0
    n = int(mask.sum())
    logger.info("  Removing %d rows with quantity <= 0.", n)
    return df[~mask].copy(), n


def remove_invalid_prices(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove rows where unit_price <= 0."""
    mask = df["unit_price"] <= 0
    n = int(mask.sum())
    logger.info("  Removing %d rows with unit_price <= 0.", n)
    return df[~mask].copy(), n


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove exact duplicate rows."""
    before = len(df)
    df = df.drop_duplicates()
    n = before - len(df)
    logger.info("  Removing %d exact duplicate rows.", n)
    return df, n


def normalize_strings(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace and title-case country names."""
    df = df.copy()
    df["description"] = df["description"].astype(str).str.strip()
    df["country"] = df["country"].astype(str).str.strip().str.title()
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    return df


def cast_types(df: pd.DataFrame) -> pd.DataFrame:
    """Cast Customer ID to integer and add revenue column."""
    df = df.copy()
    df["customer_id"] = df["customer_id"].astype(int)
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    return df


def clean(df: pd.DataFrame, persist: bool = True) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Run the full cleaning pipeline on raw data.

    Parameters
    ----------
    df:
        Raw DataFrame from the ingestion step.
    persist:
        If True (default), save cleaned CSV to data/processed/.
        Set to False in tests to avoid overwriting real processed data.

    Returns
    -------
    Tuple of (cleaned_df, quality_report_dict).
    """
    report: dict[str, Any] = {}
    report["raw_rows"] = len(df)
    report["raw_columns"] = list(df.columns)
    report["missing_values_raw"] = df.isna().sum().to_dict()
    report["duplicate_rows_raw"] = int(df.duplicated().sum())

    logger.info("=== Data Cleaning Pipeline ===")
    logger.info("Starting with %d rows.", len(df))

    df = rename_columns(df)
    df = parse_dates(df)

    df, n_null_cust = remove_null_customers(df)
    report["removed_null_customer_id"] = n_null_cust

    df, n_cancel = remove_cancellations(df)
    report["removed_cancellations"] = n_cancel

    df, n_qty = remove_invalid_quantities(df)
    report["removed_invalid_quantity"] = n_qty

    df, n_price = remove_invalid_prices(df)
    report["removed_invalid_price"] = n_price

    df = normalize_strings(df)

    df, n_dup = remove_duplicates(df)
    report["removed_duplicates"] = n_dup

    df = cast_types(df)

    report["clean_rows"] = len(df)
    report["total_removed"] = report["raw_rows"] - report["clean_rows"]
    report["missing_values_clean"] = df.isna().sum().to_dict()

    logger.info(
        "Cleaning complete. %d → %d rows (%d removed).",
        report["raw_rows"],
        report["clean_rows"],
        report["total_removed"],
    )

    # Persist cleaned data (only in pipeline mode, not tests)
    if persist:
        DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        out_path = DATA_PROCESSED_DIR / "cleaned_transactions.csv"
        df.to_csv(out_path, index=False)
        logger.info("Cleaned data saved to %s", out_path)

    return df, report
