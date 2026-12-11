"""
Entry point for the InsightPulse pipeline.

Usage:
    python run_pipeline.py           # Full pipeline with PostgreSQL
    python run_pipeline.py --skip-db # Skip DB load (offline mode)
"""
import sys

from src.pipeline import run

if __name__ == "__main__":
    skip_db = "--skip-db" in sys.argv
    success = run(skip_db=skip_db)
    sys.exit(0 if success else 1)
