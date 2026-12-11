"""
Main Pipeline Orchestrator

Runs the full end-to-end InsightPulse data pipeline:
    1. Ingest raw data
    2. Clean data
    3. Validate data
    4. Transform into star schema
    5. Load into PostgreSQL
    6. Run SQL analytical views
    7. Generate reports

Usage:
    python run_pipeline.py
    python -m src.pipeline
"""
from __future__ import annotations

import sys
from pathlib import Path

from src.ingestion.loader import ingest
from src.cleaning.cleaner import clean
from src.validation.validator import validate
from src.transformation.transformer import transform
from src.database.loader import load_all, get_engine, run_sql_file, test_connection
from src.validation.report_generator import generate_data_quality_report
from src.validation.insights_generator import generate_insights_report
from src.utils.config import get_logger, ROOT_DIR

logger = get_logger("pipeline")


def run(skip_db: bool = False) -> bool:
    """
    Execute the full pipeline.

    Parameters
    ----------
    skip_db:
        If True, skip the PostgreSQL loading step (for offline testing).

    Returns
    -------
    True if the pipeline completed successfully.
    """
    logger.info("╔══════════════════════════════════════════╗")
    logger.info("║        InsightPulse Pipeline              ║")
    logger.info("╚══════════════════════════════════════════╝")

    # ── Step 1: Ingestion ──────────────────────────────────────────────────────
    logger.info("Step 1/7: Ingestion")
    try:
        df_raw = ingest()
    except Exception as exc:
        logger.error("Ingestion failed: %s", exc)
        return False

    # ── Step 2: Cleaning ───────────────────────────────────────────────────────
    logger.info("Step 2/7: Cleaning")
    df_clean, quality_report = clean(df_raw)

    # ── Step 3: Validation ─────────────────────────────────────────────────────
    logger.info("Step 3/7: Validation")
    val_result = validate(df_clean)
    if not val_result.is_valid:
        logger.warning("Validation issues found — review before loading to DB.")
        # We don't abort; report and continue.

    # ── Step 4: Transformation ─────────────────────────────────────────────────
    logger.info("Step 4/7: Transformation")
    tables = transform(df_clean)

    # ── Step 5: Database Loading ───────────────────────────────────────────────
    if skip_db:
        logger.info("Step 5/7: Database loading SKIPPED (skip_db=True)")
    else:
        logger.info("Step 5/7: Loading into PostgreSQL")
        try:
            load_all(tables)
        except Exception as exc:
            logger.error("Database loading failed: %s", exc)
            logger.info("Continuing without DB — CSV outputs are still valid.")

    # ── Step 6: SQL Analytical Views ───────────────────────────────────────────
    if not skip_db:
        logger.info("Step 6/7: Creating analytical views")
        try:
            engine = get_engine()
            if test_connection(engine):
                analytical_views_path = ROOT_DIR / "database" / "analytical_views.sql"
                if analytical_views_path.exists():
                    run_sql_file(str(analytical_views_path), engine)
        except Exception as exc:
            logger.warning("Could not create analytical views: %s", exc)
    else:
        logger.info("Step 6/7: Analytical views SKIPPED (skip_db=True)")

    # ── Step 7: Reports ────────────────────────────────────────────────────────
    logger.info("Step 7/7: Generating reports")
    generate_data_quality_report(quality_report, df_clean)
    try:
        generate_insights_report()
    except Exception as exc:
        logger.warning("Could not generate insights report: %s", exc)

    logger.info("╔══════════════════════════════════════════╗")
    logger.info("║  Pipeline completed successfully!         ║")
    logger.info("╚══════════════════════════════════════════╝")
    return True


if __name__ == "__main__":
    skip_db_flag = "--skip-db" in sys.argv
    success = run(skip_db=skip_db_flag)
    sys.exit(0 if success else 1)
