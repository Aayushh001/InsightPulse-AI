"""
Tests for metric calculations derived from the transformed data.

These tests verify that KPI calculations produce correct results
on known fixtures where the expected output can be manually computed.
"""
import pandas as pd
import pytest


# ── Helper metric functions (mirrors logic in transformation/pipeline) ─────────

def calc_total_revenue(df: pd.DataFrame) -> float:
    return round(df["revenue"].sum(), 2)


def calc_total_orders(df: pd.DataFrame) -> int:
    return df["invoice_no"].nunique()


def calc_total_customers(df: pd.DataFrame) -> int:
    return df["customer_id"].nunique()


def calc_aov(df: pd.DataFrame) -> float:
    """Average Order Value = Total Revenue / Total Orders."""
    total_revenue = df["revenue"].sum()
    total_orders = df["invoice_no"].nunique()
    return round(total_revenue / total_orders, 2) if total_orders else 0.0


def calc_repeat_customer_rate(df: pd.DataFrame) -> float:
    """Percentage of customers with more than 1 unique invoice."""
    orders_per_customer = df.groupby("customer_id")["invoice_no"].nunique()
    repeat = (orders_per_customer > 1).sum()
    total = orders_per_customer.count()
    return round(repeat / total * 100, 2) if total else 0.0


def calc_revenue_by_customer(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("customer_id")["revenue"].sum().reset_index()


def calc_monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["year_month"] = df["invoice_date"].dt.to_period("M").astype(str)
    return df.groupby("year_month")["revenue"].sum().reset_index()


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def transactions() -> pd.DataFrame:
    """
    Known fixture with pre-calculated expected outcomes:
        - Total revenue: 15.30 + 20.34 + 13.95 + 5.10 + 13.56 + 3.75 = 72.00
        - Total orders: 3 (536365, 536366, 536367)
        - Total customers: 3 (17850, 17851, 17852)
        - AOV: 72.00 / 3 = 24.00
        - Repeat customers: 17850 appears in 2 orders → 1/3 = 33.33%
    """
    return pd.DataFrame({
        "invoice_no": ["536365", "536365", "536366", "536367", "536367", "536367"],
        "stock_code": ["85123A", "71053", "84406B", "85123A", "71053", "84029G"],
        "customer_id": [17850, 17850, 17851, 17850, 17851, 17852],
        "invoice_date": pd.to_datetime([
            "2010-12-01", "2010-12-01",
            "2010-12-02",
            "2010-12-05", "2010-12-05", "2010-12-05",
        ]),
        "unit_price": [2.55, 3.39, 4.65, 2.55, 3.39, 3.75],
        "quantity": [6, 6, 3, 2, 4, 1],
        "revenue": [15.30, 20.34, 13.95, 5.10, 13.56, 3.75],
        "country": ["United Kingdom", "United Kingdom", "Germany",
                    "United Kingdom", "Germany", "France"],
    })


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_total_revenue(transactions):
    expected = round(15.30 + 20.34 + 13.95 + 5.10 + 13.56 + 3.75, 2)
    assert calc_total_revenue(transactions) == expected


def test_total_orders(transactions):
    """3 unique invoice numbers."""
    assert calc_total_orders(transactions) == 3


def test_total_customers(transactions):
    """3 unique customers."""
    assert calc_total_customers(transactions) == 3


def test_aov(transactions):
    """AOV = 72.00 / 3 = 24.00"""
    expected = round((15.30 + 20.34 + 13.95 + 5.10 + 13.56 + 3.75) / 3, 2)
    assert calc_aov(transactions) == expected


def test_repeat_customer_rate(transactions):
    """
    Customer 17850 has invoices 536365 and 536367 → repeat.
    Customer 17851 has invoices 536366 and 536367 → repeat.
    Customer 17852 has invoice 536367 only → not repeat.
    Result: 2/3 = 66.67%.
    """
    rate = calc_repeat_customer_rate(transactions)
    assert abs(rate - 66.67) < 0.1


def test_revenue_by_customer(transactions):
    rev = calc_revenue_by_customer(transactions).set_index("customer_id")["revenue"]
    # 17850 = 15.30 + 20.34 + 5.10 = 40.74
    assert round(rev[17850], 2) == 40.74
    # 17851 = 13.95 + 13.56 = 27.51
    assert round(rev[17851], 2) == 27.51
    # 17852 = 3.75
    assert round(rev[17852], 2) == 3.75


def test_monthly_revenue(transactions):
    monthly = calc_monthly_revenue(transactions).set_index("year_month")["revenue"]
    # Dec 2010: all rows → 72.00
    assert round(monthly["2010-12"], 2) == round(15.30 + 20.34 + 13.95 + 5.10 + 13.56 + 3.75, 2)


def test_top_customer_by_revenue(transactions):
    rev = calc_revenue_by_customer(transactions)
    top = rev.loc[rev["revenue"].idxmax(), "customer_id"]
    assert top == 17850  # highest at 40.74


def test_revenue_is_quantity_times_price(transactions):
    """Revenue should equal quantity * unit_price for each row."""
    computed = (transactions["quantity"] * transactions["unit_price"]).round(2)
    assert (computed == transactions["revenue"]).all()


def test_no_negative_revenue(transactions):
    assert (transactions["revenue"] > 0).all()
