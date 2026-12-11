"""
Tests for the transformation module.
"""
import pandas as pd
import pytest

from src.transformation.transformer import (
    build_dim_date,
    build_dim_customer,
    build_dim_product,
    build_dim_region,
    build_fact_sales,
    build_rfm,
    transform,
)


@pytest.fixture
def clean_df() -> pd.DataFrame:
    """Minimal clean DataFrame for transformation testing."""
    return pd.DataFrame({
        "invoice_no": ["536365", "536365", "536366", "536367", "536367", "536367"],
        "stock_code": ["85123A", "71053", "84406B", "85123A", "71053", "84029G"],
        "description": [
            "WHITE HANGING HEART", "WHITE METAL LANTERN", "CREAM CUPID HEARTS",
            "WHITE HANGING HEART", "WHITE METAL LANTERN", "KNITTED UNION FLAG",
        ],
        "quantity": [6, 6, 3, 2, 4, 1],
        "invoice_date": pd.to_datetime([
            "2010-12-01 08:26", "2010-12-01 08:26",
            "2010-12-02 09:00", "2010-12-05 10:00",
            "2010-12-05 10:00", "2010-12-05 10:00",
        ]),
        "unit_price": [2.55, 3.39, 4.65, 2.55, 3.39, 3.75],
        "customer_id": [17850, 17850, 17851, 17850, 17851, 17852],
        "country": [
            "United Kingdom", "United Kingdom",
            "Germany",
            "United Kingdom", "Germany", "France",
        ],
        "revenue": [15.30, 20.34, 13.95, 5.10, 13.56, 3.75],
        "source_sheet": ["Year 2010-2011"] * 6,
    })


# ── dim_date ──────────────────────────────────────────────────────────────────

def test_build_dim_date_columns(clean_df):
    dim = build_dim_date(clean_df)
    expected = {"date_id", "full_date", "year", "quarter", "month", "month_name",
                "week", "day_of_week", "day_name", "is_weekend"}
    assert expected.issubset(set(dim.columns))


def test_build_dim_date_uniqueness(clean_df):
    dim = build_dim_date(clean_df)
    assert dim["date_id"].is_unique
    assert dim["full_date"].is_unique


def test_build_dim_date_date_id_format(clean_df):
    """date_id should be YYYYMMDD integer format."""
    dim = build_dim_date(clean_df)
    assert (dim["date_id"] >= 20000101).all()
    assert (dim["date_id"] <= 20991231).all()


# ── dim_customer ──────────────────────────────────────────────────────────────

def test_build_dim_customer_columns(clean_df):
    dim = build_dim_customer(clean_df)
    expected = {"customer_id", "country", "first_order_date", "last_order_date",
                "total_orders", "total_revenue", "avg_order_value",
                "is_repeat_customer", "customer_segment"}
    assert expected.issubset(set(dim.columns))


def test_build_dim_customer_no_duplicates(clean_df):
    dim = build_dim_customer(clean_df)
    assert dim["customer_id"].is_unique


def test_build_dim_customer_repeat_flag(clean_df):
    """Customer 17850 has 2 invoices → is_repeat_customer=True."""
    dim = build_dim_customer(clean_df)
    c17850 = dim[dim["customer_id"] == 17850].iloc[0]
    assert c17850["is_repeat_customer"] is True or c17850["is_repeat_customer"] == True


def test_build_dim_customer_single_order(clean_df):
    """Customer 17852 has 1 invoice → is_repeat_customer=False."""
    dim = build_dim_customer(clean_df)
    c17852 = dim[dim["customer_id"] == 17852].iloc[0]
    assert c17852["is_repeat_customer"] is False or c17852["is_repeat_customer"] == False


# ── dim_product ───────────────────────────────────────────────────────────────

def test_build_dim_product_columns(clean_df):
    dim = build_dim_product(clean_df)
    expected = {"stock_code", "description", "avg_unit_price",
                "total_quantity_sold", "total_revenue", "revenue_rank"}
    assert expected.issubset(set(dim.columns))


def test_build_dim_product_unique_stock_code(clean_df):
    dim = build_dim_product(clean_df)
    assert dim["stock_code"].is_unique


def test_build_dim_product_revenue_positive(clean_df):
    dim = build_dim_product(clean_df)
    assert (dim["total_revenue"] > 0).all()


# ── dim_region ────────────────────────────────────────────────────────────────

def test_build_dim_region_columns(clean_df):
    dim = build_dim_region(clean_df)
    expected = {"region_id", "country", "total_revenue", "total_orders", "total_customers"}
    assert expected.issubset(set(dim.columns))


def test_build_dim_region_unique_country(clean_df):
    dim = build_dim_region(clean_df)
    assert dim["country"].is_unique


def test_build_dim_region_count(clean_df):
    """Fixture has 3 countries: UK, Germany, France."""
    dim = build_dim_region(clean_df)
    assert len(dim) == 3


# ── fact_sales ────────────────────────────────────────────────────────────────

def test_build_fact_sales_columns(clean_df):
    dim_date = build_dim_date(clean_df)
    dim_region = build_dim_region(clean_df)
    fact = build_fact_sales(clean_df, dim_region, dim_date)
    expected = {"sale_id", "invoice_no", "stock_code", "customer_id",
                "date_id", "region_id", "quantity", "unit_price", "revenue", "year_month"}
    assert expected.issubset(set(fact.columns))


def test_build_fact_sales_row_count(clean_df):
    """Fact table should have same row count as input."""
    dim_date = build_dim_date(clean_df)
    dim_region = build_dim_region(clean_df)
    fact = build_fact_sales(clean_df, dim_region, dim_date)
    assert len(fact) == len(clean_df)


def test_build_fact_sales_no_null_region(clean_df):
    dim_date = build_dim_date(clean_df)
    dim_region = build_dim_region(clean_df)
    fact = build_fact_sales(clean_df, dim_region, dim_date)
    assert fact["region_id"].isna().sum() == 0


# ── RFM ──────────────────────────────────────────────────────────────────────

def test_build_rfm_columns(clean_df):
    rfm = build_rfm(clean_df)
    expected = {"customer_id", "recency", "frequency", "monetary",
                "r_score", "f_score", "m_score", "rfm_score", "rfm_segment"}
    assert expected.issubset(set(rfm.columns))


def test_build_rfm_scores_in_range(clean_df):
    rfm = build_rfm(clean_df)
    assert rfm["r_score"].between(1, 5).all()
    assert rfm["f_score"].between(1, 5).all()
    assert rfm["m_score"].between(1, 5).all()


def test_build_rfm_unique_customers(clean_df):
    rfm = build_rfm(clean_df)
    assert rfm["customer_id"].is_unique


def test_build_rfm_segment_values(clean_df):
    rfm = build_rfm(clean_df)
    valid_segments = {"Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"}
    assert set(rfm["rfm_segment"].unique()).issubset(valid_segments)


# ── Full transform() ──────────────────────────────────────────────────────────

def test_transform_returns_all_tables(clean_df):
    tables = transform(clean_df, persist=False)
    expected_keys = {"dim_date", "dim_customer", "dim_product", "dim_region", "fact_sales", "rfm_analysis"}
    assert expected_keys.issubset(set(tables.keys()))
