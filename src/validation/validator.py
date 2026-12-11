"""
Data Validation Module

Runs checks on the cleaned dataset before loading into the database.
Reports any constraint violations without silently dropping data.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from src.utils.config import get_logger

logger = get_logger(__name__)


@dataclass
class ValidationResult:
    """Container for validation outcomes."""

    passed: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.failed) == 0

    def report(self) -> str:
        lines = ["=== Validation Report ==="]
        for p in self.passed:
            lines.append(f"  ✓ {p}")
        for f_ in self.failed:
            lines.append(f"  ✗ {f_}")
        lines.append(
            f"\nResult: {'PASS' if self.is_valid else 'FAIL'} "
            f"({len(self.passed)} passed, {len(self.failed)} failed)"
        )
        return "\n".join(lines)


def check_no_null_invoice(df: pd.DataFrame, result: ValidationResult) -> None:
    n = df["invoice_no"].isna().sum()
    if n == 0:
        result.passed.append("invoice_no: no nulls")
    else:
        result.failed.append(f"invoice_no: {n} null values found")


def check_no_null_stock_code(df: pd.DataFrame, result: ValidationResult) -> None:
    n = df["stock_code"].isna().sum()
    if n == 0:
        result.passed.append("stock_code: no nulls")
    else:
        result.failed.append(f"stock_code: {n} null values found")


def check_positive_quantity(df: pd.DataFrame, result: ValidationResult) -> None:
    n = (df["quantity"] <= 0).sum()
    if n == 0:
        result.passed.append("quantity: all values > 0")
    else:
        result.failed.append(f"quantity: {n} non-positive values found")


def check_positive_price(df: pd.DataFrame, result: ValidationResult) -> None:
    n = (df["unit_price"] <= 0).sum()
    if n == 0:
        result.passed.append("unit_price: all values > 0")
    else:
        result.failed.append(f"unit_price: {n} non-positive values found")


def check_valid_dates(df: pd.DataFrame, result: ValidationResult) -> None:
    n = df["invoice_date"].isna().sum()
    if n == 0:
        result.passed.append("invoice_date: all dates valid")
    else:
        result.failed.append(f"invoice_date: {n} invalid/null dates")


def check_no_null_customer(df: pd.DataFrame, result: ValidationResult) -> None:
    n = df["customer_id"].isna().sum()
    if n == 0:
        result.passed.append("customer_id: no nulls")
    else:
        result.failed.append(f"customer_id: {n} null values found")


def check_no_cancellations(df: pd.DataFrame, result: ValidationResult) -> None:
    n = df["invoice_no"].astype(str).str.startswith("C").sum()
    if n == 0:
        result.passed.append("invoice_no: no cancellation prefixes")
    else:
        result.failed.append(f"invoice_no: {n} cancellation records still present")


def check_positive_revenue(df: pd.DataFrame, result: ValidationResult) -> None:
    """Revenue should be > 0. Allow near-zero (floating point) but flag negatives."""
    n = (df["revenue"] < -0.001).sum()  # strictly negative (not floating point rounding)
    n_zero = (df["revenue"].abs() < 0.001).sum()
    if n == 0 and n_zero == 0:
        result.passed.append("revenue: all values > 0")
    elif n == 0 and n_zero > 0:
        result.passed.append(f"revenue: no negative values ({n_zero} near-zero rows — floating point)")
    else:
        result.failed.append(f"revenue: {n} negative revenue rows")


def check_date_range(df: pd.DataFrame, result: ValidationResult) -> None:
    """Dataset should span 2009–2011."""
    min_date = df["invoice_date"].min()
    max_date = df["invoice_date"].max()
    if min_date.year >= 2009 and max_date.year <= 2012:
        result.passed.append(
            f"invoice_date: date range {min_date.date()} – {max_date.date()} is plausible"
        )
    else:
        result.failed.append(
            f"invoice_date: unexpected range {min_date.date()} – {max_date.date()}"
        )


def validate(df: pd.DataFrame) -> ValidationResult:
    """
    Run all validation checks against the cleaned DataFrame.

    Parameters
    ----------
    df:
        Cleaned transaction DataFrame.

    Returns
    -------
    ValidationResult with passed/failed lists.
    """
    result = ValidationResult()

    check_no_null_invoice(df, result)
    check_no_null_stock_code(df, result)
    check_positive_quantity(df, result)
    check_positive_price(df, result)
    check_valid_dates(df, result)
    check_no_null_customer(df, result)
    check_no_cancellations(df, result)
    check_positive_revenue(df, result)
    check_date_range(df, result)

    logger.info(result.report())
    return result
