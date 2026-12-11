"""
Database Loader Module

Loads transformed DataFrames into PostgreSQL using SQLAlchemy.
Uses psycopg driver (v3).

Strategy:
    - Schema is created by schema.sql (applied via docker-entrypoint-initdb.d or manually).
    - This module uses `if_exists='replace'` for dev convenience.
    - In production, use `if_exists='append'` with truncate-first.
"""
from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.utils.config import DATABASE_URL, get_logger

logger = get_logger(__name__)


def get_engine() -> Engine:
    """Create and return a SQLAlchemy engine."""
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    return engine


def test_connection(engine: Engine) -> bool:
    """Return True if the database is reachable."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection: OK")
        return True
    except Exception as exc:
        logger.error("Database connection failed: %s", exc)
        return False


def load_table(
    df: pd.DataFrame,
    table_name: str,
    engine: Engine,
    if_exists: str = "replace",
    index: bool = False,
) -> None:
    """
    Load a DataFrame into a PostgreSQL table.

    Parameters
    ----------
    df         : DataFrame to load.
    table_name : Target table name.
    engine     : SQLAlchemy engine.
    if_exists  : 'replace' (drop & recreate) or 'append'.
    index      : Whether to write the DataFrame index as a column.
    """
    logger.info("  Loading %s (%d rows) …", table_name, len(df))
    df.to_sql(table_name, engine, if_exists=if_exists, index=index, method="multi", chunksize=5000)
    logger.info("  ✓ %s loaded.", table_name)


def load_all(tables: dict[str, pd.DataFrame]) -> None:
    """
    Load all transformed tables into PostgreSQL.

    Parameters
    ----------
    tables: Dict mapping table name → DataFrame.
    """
    engine = get_engine()
    if not test_connection(engine):
        raise ConnectionError(
            "Cannot reach PostgreSQL. Is Docker running? "
            "Check your .env credentials."
        )

    logger.info("=== Loading Tables into PostgreSQL ===")
    # Load dimensions first, then fact (FK dependency order)
    load_order = [
        "dim_date",
        "dim_region",
        "dim_customer",
        "dim_product",
        "fact_sales",
        "rfm_analysis",
    ]

    for name in load_order:
        if name in tables:
            load_table(tables[name], name, engine)

    # Also load any extra tables not in the explicit order
    for name, df in tables.items():
        if name not in load_order:
            load_table(df, name, engine)

    logger.info("All tables loaded successfully.")


def run_sql_file(sql_path: str, engine: Engine) -> None:
    """Execute a SQL file against the connected database."""
    with open(sql_path, "r", encoding="utf-8") as fh:
        sql = fh.read()
    with engine.connect() as conn:
        for statement in sql.split(";"):
            stmt = statement.strip()
            if stmt:
                conn.execute(text(stmt))
        conn.commit()
    logger.info("Executed SQL file: %s", sql_path)
