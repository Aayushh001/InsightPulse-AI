"""
Data Ingestion Module

Downloads the UCI Online Retail II dataset (if not already present) and
loads it into a pandas DataFrame. The raw file is NEVER modified.

Dataset: UCI Online Retail II
URL: https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip
License: Creative Commons Attribution 4.0 International (CC BY 4.0)

Columns (raw):
    Invoice      : Invoice number (string). 'C' prefix = cancellation
    StockCode    : Product code (string)
    Description  : Product description (string)
    Quantity     : Number of units per transaction (int)
    InvoiceDate  : Invoice date and time (datetime)
    Price        : Unit price in GBP (float)
    Customer ID  : Customer number (float — has NaNs)
    Country      : Country name (string)
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

from src.utils.config import DATA_RAW_DIR, get_logger

logger = get_logger(__name__)

DATASET_URL = (
    "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
)
ZIP_NAME = "online_retail_ii.zip"
EXCEL_NAME = "online_retail_II.xlsx"


def download_dataset(force: bool = False) -> Path:
    """
    Download the Online Retail II dataset zip from UCI if not already present.

    Parameters
    ----------
    force:
        Re-download even if the file already exists.

    Returns
    -------
    Path to the extracted Excel file.
    """
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    excel_path = DATA_RAW_DIR / EXCEL_NAME
    zip_path = DATA_RAW_DIR / ZIP_NAME

    if excel_path.exists() and not force:
        logger.info("Raw dataset already present: %s", excel_path)
        return excel_path

    logger.info("Downloading dataset from %s …", DATASET_URL)
    response = requests.get(DATASET_URL, stream=True, timeout=120)
    response.raise_for_status()

    with open(zip_path, "wb") as fh:
        for chunk in response.iter_content(chunk_size=8192):
            fh.write(chunk)
    logger.info("Download complete (%s bytes).", zip_path.stat().st_size)

    # Extract the zip
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        logger.info("Zip contents: %s", names)
        # Find the xlsx file
        xlsx_files = [n for n in names if n.lower().endswith(".xlsx")]
        if not xlsx_files:
            raise FileNotFoundError(f"No .xlsx found in zip. Contents: {names}")
        target = xlsx_files[0]
        logger.info("Extracting %s …", target)
        with zf.open(target) as src, open(excel_path, "wb") as dst:
            dst.write(src.read())

    logger.info("Dataset extracted to %s", excel_path)
    return excel_path


def load_raw_data(excel_path: Path | None = None) -> pd.DataFrame:
    """
    Load both sheets of the Online Retail II Excel file and combine them.

    The file contains two sheets:
        Year 2009-2010
        Year 2010-2011

    Returns
    -------
    Combined DataFrame with an added 'source_sheet' column.
    """
    if excel_path is None:
        excel_path = DATA_RAW_DIR / EXCEL_NAME

    if not excel_path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {excel_path}. "
            "Run download_dataset() first."
        )

    logger.info("Loading raw data from %s …", excel_path)
    dfs = []
    xl = pd.ExcelFile(excel_path, engine="openpyxl")
    for sheet in xl.sheet_names:
        logger.info("  Reading sheet: %s", sheet)
        df = xl.parse(sheet)
        df["source_sheet"] = sheet
        dfs.append(df)

    combined = pd.concat(dfs, ignore_index=True)
    logger.info(
        "Raw data loaded: %s rows × %s columns", len(combined), len(combined.columns)
    )
    return combined


def ingest() -> pd.DataFrame:
    """
    Full ingestion step: download (if needed) then load raw data.

    Returns
    -------
    Raw DataFrame — untouched except for concatenation.
    """
    path = download_dataset()
    df = load_raw_data(path)
    # Save a snapshot for audit trail
    snapshot_path = DATA_RAW_DIR / "raw_snapshot.csv"
    df.to_csv(snapshot_path, index=False)
    logger.info("Raw snapshot saved to %s", snapshot_path)
    return df
