"""
Exploratory Data Analysis — InsightPulse
=========================================
This script generates charts from the processed data and saves them to screenshots/.
Run this AFTER the pipeline has completed.

Usage:
    python src/eda/eda_analysis.py
"""
from __future__ import annotations

import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for script execution
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from src.utils.config import DATA_PROCESSED_DIR, ROOT_DIR, get_logger

warnings.filterwarnings("ignore")
logger = get_logger(__name__)

SCREENSHOTS_DIR = ROOT_DIR / "screenshots"
SCREENSHOTS_DIR.mkdir(exist_ok=True)

# ── Style ──────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#1a1a2e",
    "axes.facecolor": "#16213e",
    "axes.edgecolor": "#0f3460",
    "axes.labelcolor": "#e0e0e0",
    "xtick.color": "#b0b0b0",
    "ytick.color": "#b0b0b0",
    "text.color": "#e0e0e0",
    "grid.color": "#0f3460",
    "grid.linewidth": 0.5,
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
})

PALETTE = ["#e94560", "#0f3460", "#16213e", "#533483", "#05c46b",
           "#f5a623", "#4fc3f7", "#ef5350", "#66bb6a", "#ab47bc"]


def load_data() -> dict[str, pd.DataFrame]:
    logger.info("Loading processed data …")
    fact = pd.read_csv(DATA_PROCESSED_DIR / "fact_sales.csv")
    dim_customer = pd.read_csv(DATA_PROCESSED_DIR / "dim_customer.csv")
    dim_product = pd.read_csv(DATA_PROCESSED_DIR / "dim_product.csv")
    dim_region = pd.read_csv(DATA_PROCESSED_DIR / "dim_region.csv")
    rfm = pd.read_csv(DATA_PROCESSED_DIR / "rfm_analysis.csv")
    return {
        "fact": fact,
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_region": dim_region,
        "rfm": rfm,
    }


def save_fig(fig: plt.Figure, name: str) -> None:
    path = SCREENSHOTS_DIR / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    logger.info("Saved chart: %s", path)


# ── Chart 1: Monthly Revenue Trend ────────────────────────────────────────────
def chart_monthly_revenue(fact: pd.DataFrame) -> None:
    monthly = fact.groupby("year_month")["revenue"].sum().reset_index()
    monthly = monthly.sort_values("year_month")

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor("#1a1a2e")

    x = range(len(monthly))
    ax.fill_between(x, monthly["revenue"], alpha=0.25, color="#e94560")
    ax.plot(x, monthly["revenue"], color="#e94560", linewidth=2.5, marker="o", markersize=4)

    ax.set_xticks(x)
    ax.set_xticklabels(monthly["year_month"], rotation=45, ha="right", fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v/1000:.0f}K"))
    ax.set_title("Monthly Revenue Trend", pad=14)
    ax.set_xlabel("Year-Month")
    ax.set_ylabel("Revenue (£)")
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "01_monthly_revenue")


# ── Chart 2: Revenue by Country (Top 10) ──────────────────────────────────────
def chart_revenue_by_country(dim_region: pd.DataFrame) -> None:
    top10 = dim_region.head(10).copy()
    top10 = top10.sort_values("total_revenue")

    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor("#1a1a2e")

    bars = ax.barh(top10["country"], top10["total_revenue"],
                   color=[PALETTE[i % len(PALETTE)] for i in range(len(top10))])

    for bar in bars:
        w = bar.get_width()
        ax.text(w * 1.01, bar.get_y() + bar.get_height() / 2,
                f"£{w/1000:.0f}K", va="center", fontsize=9)

    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v/1000:.0f}K"))
    ax.set_title("Revenue by Country (Top 10)", pad=14)
    ax.set_xlabel("Total Revenue (£)")
    ax.grid(axis="x", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "02_revenue_by_country")


# ── Chart 3: Top 15 Products by Revenue ───────────────────────────────────────
def chart_top_products(dim_product: pd.DataFrame) -> None:
    top15 = dim_product.sort_values("total_revenue", ascending=False).head(15).copy()
    top15 = top15.sort_values("total_revenue")
    labels = [f"{r['stock_code']}" for _, r in top15.iterrows()]

    fig, ax = plt.subplots(figsize=(10, 8))
    fig.patch.set_facecolor("#1a1a2e")

    bars = ax.barh(labels, top15["total_revenue"], color="#05c46b")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v/1000:.0f}K"))
    ax.set_title("Top 15 Products by Revenue", pad=14)
    ax.set_xlabel("Total Revenue (£)")
    ax.grid(axis="x", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "03_top_products")


# ── Chart 4: Customer Segment Distribution ─────────────────────────────────────
def chart_customer_segments(dim_customer: pd.DataFrame) -> None:
    seg = dim_customer.groupby("customer_segment")["total_revenue"].sum().sort_values(ascending=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor("#1a1a2e")

    # Count pie
    counts = dim_customer["customer_segment"].value_counts()
    ax1.pie(counts, labels=counts.index, autopct="%1.1f%%", colors=PALETTE[:len(counts)],
            textprops={"color": "#e0e0e0"}, startangle=140)
    ax1.set_title("Customer Count by Segment")

    # Revenue bar
    ax2.bar(seg.index, seg.values, color=PALETTE[:len(seg)])
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v/1000:.0f}K"))
    ax2.set_title("Revenue by Customer Segment")
    ax2.set_ylabel("Revenue (£)")
    ax2.tick_params(axis="x", rotation=20)
    ax2.grid(axis="y", alpha=0.4)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.suptitle("Customer Segment Analysis", fontsize=15, y=1.01)
    fig.tight_layout()
    save_fig(fig, "04_customer_segments")


# ── Chart 5: RFM Segment Distribution ─────────────────────────────────────────
def chart_rfm_segments(rfm: pd.DataFrame) -> None:
    seg = rfm.groupby("rfm_segment").agg(
        count=("customer_id", "count"),
        revenue=("monetary", "sum"),
    ).sort_values("revenue", ascending=False)

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#1a1a2e")

    x = range(len(seg))
    bars = ax.bar(x, seg["revenue"], color=[PALETTE[i] for i in range(len(seg))], width=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(seg.index, rotation=15, ha="right")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v/1000:.0f}K"))

    for bar, cnt in zip(bars, seg["count"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                f"n={cnt:,}", ha="center", fontsize=9)

    ax.set_title("RFM Segment Revenue Distribution", pad=14)
    ax.set_ylabel("Total Revenue (£)")
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "05_rfm_segments")


# ── Chart 6: Pareto Curve ──────────────────────────────────────────────────────
def chart_pareto(dim_product: pd.DataFrame) -> None:
    dp = dim_product.sort_values("total_revenue", ascending=False).copy()
    dp["cum_pct"] = dp["total_revenue"].cumsum() / dp["total_revenue"].sum() * 100
    dp["product_pct"] = np.arange(1, len(dp) + 1) / len(dp) * 100

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#1a1a2e")

    ax.plot(dp["product_pct"], dp["cum_pct"], color="#e94560", linewidth=2)
    ax.axhline(80, color="#f5a623", linestyle="--", alpha=0.7, label="80% Revenue")
    ax.axvline(dp.loc[dp["cum_pct"] <= 80, "product_pct"].max(), color="#05c46b",
               linestyle="--", alpha=0.7, label="Pareto threshold")
    ax.fill_between(dp["product_pct"], dp["cum_pct"], alpha=0.15, color="#e94560")

    ax.set_title("Pareto Curve — Product Revenue Concentration", pad=14)
    ax.set_xlabel("% of Products (ranked by revenue)")
    ax.set_ylabel("Cumulative % of Revenue")
    ax.legend(facecolor="#16213e", edgecolor="#0f3460")
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "06_pareto_curve")


# ── Chart 7: Orders by Day of Week ────────────────────────────────────────────
def chart_orders_by_dow(fact: pd.DataFrame) -> None:
    # Build date from year_month (approximate — month granularity is all we have)
    # Use a simple proxy if full date not available
    fact_daily = fact.groupby("year_month")["invoice_no"].nunique().reset_index()
    fact_daily.columns = ["year_month", "orders"]
    fact_daily = fact_daily.sort_values("year_month")

    fig, ax = plt.subplots(figsize=(12, 4))
    fig.patch.set_facecolor("#1a1a2e")

    ax.bar(range(len(fact_daily)), fact_daily["orders"], color="#4fc3f7", width=0.7)
    ax.set_xticks(range(len(fact_daily)))
    ax.set_xticklabels(fact_daily["year_month"], rotation=45, ha="right", fontsize=9)
    ax.set_title("Monthly Order Volume", pad=14)
    ax.set_ylabel("Number of Orders")
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "07_monthly_orders")


# ── Chart 8: Customer Revenue Distribution ────────────────────────────────────
def chart_customer_revenue_dist(dim_customer: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#1a1a2e")

    # Clip to 95th percentile to avoid extreme outlier skew
    cap = dim_customer["total_revenue"].quantile(0.95)
    data = dim_customer[dim_customer["total_revenue"] <= cap]["total_revenue"]

    ax.hist(data, bins=50, color="#e94560", edgecolor="#1a1a2e", alpha=0.85)
    ax.set_title("Customer Revenue Distribution (≤95th percentile)", pad=14)
    ax.set_xlabel("Total Revenue (£)")
    ax.set_ylabel("Number of Customers")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v:,.0f}"))
    ax.grid(axis="y", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_fig(fig, "08_customer_revenue_dist")


def run_eda() -> None:
    data = load_data()
    fact = data["fact"]
    dim_customer = data["dim_customer"]
    dim_product = data["dim_product"]
    dim_region = data["dim_region"]
    rfm = data["rfm"]

    logger.info("Generating %d charts …", 8)
    chart_monthly_revenue(fact)
    chart_revenue_by_country(dim_region)
    chart_top_products(dim_product)
    chart_customer_segments(dim_customer)
    chart_rfm_segments(rfm)
    chart_pareto(dim_product)
    chart_orders_by_dow(fact)
    chart_customer_revenue_dist(dim_customer)
    logger.info("All charts saved to %s", SCREENSHOTS_DIR)


if __name__ == "__main__":
    run_eda()
