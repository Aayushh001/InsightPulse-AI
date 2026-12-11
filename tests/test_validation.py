"""
Tests for the data validation module.
"""
import pandas as pd
import pytest

from src.validation.validator import (
    validate,
    check_no_null_invoice,
    check_positive_quantity,
    check_positive_price,
    check_no_cancellations,
    check_positive_revenue,
    check_valid_dates,
    ValidationResult,
)


@pytest.fixture
def clean_df() -> pd.DataFrame:
    """A fully clean DataFrame that should pass all validations."""
    return pd.DataFrame({
        "invoice_no": ["536365", "536366", "536367"],
        "stock_code": ["85123A", "71053", "84406B"],
        "description": ["WHITE HANGING HEART", "WHITE METAL LANTERN", "CREAM CUPID HEARTS"],
        "quantity": [6, 6, 3],
        "invoice_date": pd.to_datetime(["2010-12-01", "2010-12-02", "2010-12-03"]),
        "unit_price": [2.55, 3.39, 4.65],
        "customer_id": [17850, 17851, 17852],
        "country": ["United Kingdom", "Germany", "United Kingdom"],
        "revenue": [15.30, 20.34, 13.95],
        "source_sheet": ["Year 2010-2011"] * 3,
    })


def test_validate_passes_on_clean_data(clean_df):
    result = validate(clean_df)
    assert result.is_valid, f"Unexpected failures: {result.failed}"


def test_null_invoice_detected():
    result = ValidationResult()
    df = pd.DataFrame({"invoice_no": [None, "536366"]})
    check_no_null_invoice(df, result)
    assert len(result.failed) == 1
    assert "invoice_no" in result.failed[0]


def test_negative_quantity_detected():
    result = ValidationResult()
    df = pd.DataFrame({"quantity": [5, -1, 3]})
    check_positive_quantity(df, result)
    assert len(result.failed) == 1


def test_zero_price_detected():
    result = ValidationResult()
    df = pd.DataFrame({"unit_price": [2.50, 0.0, 1.99]})
    check_positive_price(df, result)
    assert len(result.failed) == 1


def test_cancellation_detected():
    result = ValidationResult()
    df = pd.DataFrame({"invoice_no": ["536365", "C536366", "536367"]})
    check_no_cancellations(df, result)
    assert len(result.failed) == 1
    assert "1 cancellation" in result.failed[0]


def test_negative_revenue_detected():
    result = ValidationResult()
    df = pd.DataFrame({"revenue": [15.30, -5.0, 13.95]})
    check_positive_revenue(df, result)
    # -5.0 is clearly negative (< -0.001), should fail
    assert len(result.failed) == 1


def test_null_dates_detected():
    result = ValidationResult()
    df = pd.DataFrame({"invoice_date": pd.to_datetime([None, "2010-12-01"])})
    check_valid_dates(df, result)
    assert len(result.failed) == 1


def test_validation_result_report():
    result = ValidationResult()
    result.passed.append("test passed")
    result.failed.append("test failed")
    report = result.report()
    assert "FAIL" in report
    assert "1 passed" in report
    assert "1 failed" in report


def test_validation_result_is_valid_true():
    result = ValidationResult()
    result.passed.append("check passed")
    assert result.is_valid is True


def test_validation_result_is_valid_false():
    result = ValidationResult()
    result.failed.append("check failed")
    assert result.is_valid is False
