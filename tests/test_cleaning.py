"""
Tests for the data cleaning module.
"""
import pandas as pd
import pytest

from src.cleaning.cleaner import (
    rename_columns,
    parse_dates,
    remove_cancellations,
    remove_null_customers,
    remove_invalid_quantities,
    remove_invalid_prices,
    remove_duplicates,
    normalize_strings,
    cast_types,
    clean,
)


@pytest.fixture
def raw_sample() -> pd.DataFrame:
    """Minimal raw DataFrame mimicking the UCI Online Retail II schema.

    Row breakdown:
        0: 536365 - valid
        1: 536366 - valid
        2: C536367 - cancellation (Invoice starts with C)
        3: 536368 - null Customer ID
        4: 536369 - qty = 0 (invalid), has valid customer
        5: 536370 - price = 0 (invalid), has valid customer
        6: 536365 - exact duplicate of row 0
    """
    return pd.DataFrame({
        "Invoice": ["536365", "536366", "C536367", "536368", "536369", "536370", "536365"],
        "StockCode": ["85123A", "71053", "84406B", "84029E", "84029G", "22752", "85123A"],
        "Description": [
            " WHITE HANGING HEART ", "WHITE METAL LANTERN", "CREAM CUPID HEARTS",
            "SET OF 3 WICKER", "KNITTED UNION FLAG", "HOME BUILDING BLOCK WORD",
            " WHITE HANGING HEART ",
        ],
        "Quantity": [6, 6, 3, 4, 0, 5, 6],
        "InvoiceDate": [
            "2010-12-01 08:26:00", "2010-12-01 08:28:00", "2010-12-01 09:00:00",
            "2010-12-01 09:05:00", "2010-12-01 09:10:00", "2010-12-01 09:15:00",
            "2010-12-01 08:26:00",
        ],
        "Price": [2.55, 3.39, 4.65, 2.10, 3.75, 0.0, 2.55],
        "Customer ID": [17850.0, 17851.0, 17850.0, None, 17852.0, 17853.0, 17850.0],
        "Country": [
            "  united kingdom  ", "Germany", "United Kingdom",
            "France", "France", "Germany", "  united kingdom  ",
        ],
        "source_sheet": ["Year 2010-2011"] * 7,
    })


def test_rename_columns(raw_sample):
    df = rename_columns(raw_sample)
    assert "invoice_no" in df.columns
    assert "stock_code" in df.columns
    assert "unit_price" in df.columns
    assert "customer_id" in df.columns
    assert "Invoice" not in df.columns


def test_parse_dates(raw_sample):
    df = rename_columns(raw_sample)
    df = parse_dates(df)
    assert pd.api.types.is_datetime64_any_dtype(df["invoice_date"])


def test_remove_cancellations(raw_sample):
    df = rename_columns(raw_sample)
    df, n = remove_cancellations(df)
    assert n == 1
    assert not df["invoice_no"].astype(str).str.startswith("C").any()


def test_remove_null_customers(raw_sample):
    df = rename_columns(raw_sample)
    df, n = remove_null_customers(df)
    assert n == 1
    assert df["customer_id"].isna().sum() == 0


def test_remove_invalid_quantities(raw_sample):
    """Row 4 (536369) has quantity=0 and a valid non-null customer."""
    df = rename_columns(raw_sample)
    df = df[~df["invoice_no"].astype(str).str.startswith("C")].copy()
    df = df[df["customer_id"].notna()].copy()
    df, n = remove_invalid_quantities(df)
    assert n == 1, f"Expected 1 row removed (qty=0), got {n}"
    assert (df["quantity"] > 0).all()


def test_remove_invalid_prices(raw_sample):
    """Row 5 (536370) has unit_price=0.0 and valid customer."""
    df = rename_columns(raw_sample)
    df = df[~df["invoice_no"].astype(str).str.startswith("C")].copy()
    df = df[df["customer_id"].notna()].copy()
    df = df[df["quantity"] > 0].copy()
    df, n = remove_invalid_prices(df)
    assert n == 1, f"Expected 1 row removed (price=0), got {n}"
    assert (df["unit_price"] > 0).all()


def test_remove_duplicates(raw_sample):
    """Row 6 is an exact duplicate of row 0."""
    df = rename_columns(raw_sample)
    df, n = remove_duplicates(df)
    assert n == 1


def test_normalize_strings(raw_sample):
    df = rename_columns(raw_sample)
    df = normalize_strings(df)
    assert not df["description"].str.startswith(" ").any()
    assert not df["description"].str.endswith(" ").any()
    assert "United Kingdom" in df["country"].values
    assert df["stock_code"].str.match(r"^[A-Z0-9]+$").all()


def test_cast_types(raw_sample):
    df = rename_columns(raw_sample)
    df = df[df["customer_id"].notna()].copy()
    df = df[df["quantity"] > 0].copy()
    df = df[df["unit_price"] > 0].copy()
    df = cast_types(df)
    assert df["customer_id"].dtype in [int, "int64", "int32"]
    assert "revenue" in df.columns
    assert (df["revenue"] > 0).all()


def test_full_clean_pipeline(raw_sample):
    """End-to-end clean() should produce valid output and a populated report."""
    df_clean, report = clean(raw_sample, persist=False)
    assert report["raw_rows"] == 7
    assert report["clean_rows"] < report["raw_rows"]
    assert report["clean_rows"] > 0
    assert "revenue" in df_clean.columns
    assert (df_clean["revenue"] > 0).all()
    assert not df_clean["invoice_no"].astype(str).str.startswith("C").any()
    assert df_clean["customer_id"].isna().sum() == 0
