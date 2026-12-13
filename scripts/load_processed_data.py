
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text, Date, DateTime

from src.utils.config import DATABASE_URL, get_logger

logger = get_logger(__name__)

DATA_DIR = Path("data/processed")

LOAD_ORDER = [
    "dim_date",
    "dim_region",
    "dim_customer",
    "dim_product",
    "fact_sales",
    "rfm_analysis",
]

CSV_DTYPES = {
    "fact_sales": {
        "invoice_no": "string",
        "stock_code": "string",
    },
    "dim_product": {
        "stock_code": "string",
    },
}

DATE_COLUMNS = {
    "dim_date": ["full_date"],
    "dim_customer": [
        "first_order_date",
        "last_order_date",
    ],
}

SQL_DTYPES = {
    "dim_date": {
        "full_date": Date(),
    },
    "dim_customer": {
        "first_order_date": DateTime(),
        "last_order_date": DateTime(),
    },
}


def load_data():
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        echo=False,
    )

    try:
        with engine.begin() as connection:

            # 1. Verify that all destination tables exist.
            for table in LOAD_ORDER:
                exists = connection.execute(
                    text("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM information_schema.tables
                            WHERE table_schema = 'public'
                              AND table_name = :table
                        )
                    """),
                    {"table": table},
                ).scalar()

                if not exists:
                    raise RuntimeError(
                        f"Database table does not exist: {table}"
                    )

            # 2. Stop if any destination table is not empty.
            for table in LOAD_ORDER:
                count = connection.execute(
                    text(
                        f'SELECT COUNT(*) FROM public."{table}"'
                    )
                ).scalar()

                if count != 0:
                    raise RuntimeError(
                        f"{table} already contains {count} records. "
                        "Loading stopped to prevent duplicates."
                    )

            expected_counts = {}

            # 3. Load data in foreign-key dependency order.
            for table in LOAD_ORDER:
                csv_path = DATA_DIR / f"{table}.csv"

                if not csv_path.exists():
                    raise FileNotFoundError(
                        f"CSV file not found: {csv_path}"
                    )

                logger.info("Reading %s...", csv_path)

                df = pd.read_csv(
                    csv_path,
                    dtype=CSV_DTYPES.get(table),
                    parse_dates=DATE_COLUMNS.get(table, []),
                )

                # Convert timestamps to native Python date/datetime objects.
                for column in DATE_COLUMNS.get(table, []):
                    parsed = pd.to_datetime(
                        df[column],
                        errors="raise",
                    )

                    if column == "full_date":
                        df[column] = parsed.dt.date
                    else:
                        df[column] = parsed.dt.to_pydatetime()

                expected_counts[table] = len(df)

                logger.info(
                    "Loading %s: %s records",
                    table,
                    len(df),
                )

                # 4. Insert into existing tables without replacing them.
                df.to_sql(
                    name=table,
                    con=connection,
                    schema="public",
                    if_exists="append",
                    index=False,
                    chunksize=1000,
                    method=None,
                    dtype=SQL_DTYPES.get(table),
                )

                logger.info("Inserted %s successfully.", table)

                del df

            # 5. Verify all inserted record counts.
            for table, expected in expected_counts.items():
                actual = connection.execute(
                    text(
                        f'SELECT COUNT(*) FROM public."{table}"'
                    )
                ).scalar()

                if actual != expected:
                    raise RuntimeError(
                        f"Count mismatch in {table}: "
                        f"expected {expected}, found {actual}"
                    )

                logger.info(
                    "Verified %s: %s records",
                    table,
                    actual,
                )

        logger.info(
            "SUCCESS: All datasets loaded and verified."
        )

    except Exception:
        logger.exception(
            "Database loading failed. Transaction rolled back."
        )
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    load_data()
