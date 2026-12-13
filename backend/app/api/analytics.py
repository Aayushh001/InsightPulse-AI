
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.core.database import get_db

router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Business Analytics"]
)


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    """Return key business performance indicators."""

    query = text("""
        SELECT
            COALESCE(SUM(revenue), 0) AS total_revenue,
            COUNT(DISTINCT invoice_no) AS total_orders,
            COUNT(DISTINCT customer_id) AS total_customers,
            COUNT(DISTINCT stock_code) AS total_products,
            COALESCE(SUM(quantity), 0) AS units_sold
        FROM fact_sales
    """)

    try:
        result = db.execute(query).mappings().one()
        return dict(result)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve business overview."
        )


@router.get("/monthly-revenue")
def get_monthly_revenue(db: Session = Depends(get_db)):
    """Return monthly revenue and order trends."""

    query = text("""
        SELECT
            year_month,
            COALESCE(SUM(revenue), 0) AS revenue,
            COUNT(DISTINCT invoice_no) AS total_orders
        FROM fact_sales
        GROUP BY year_month
        ORDER BY year_month
    """)

    try:
        results = db.execute(query).mappings().all()
        return {"data": [dict(row) for row in results]}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve monthly revenue."
        )


@router.get("/regions")
def get_region_performance(db: Session = Depends(get_db)):
    """Return revenue performance by country."""

    query = text("""
        SELECT
            r.country,
            SUM(f.revenue) AS total_revenue,
            COUNT(DISTINCT f.invoice_no) AS total_orders,
            COUNT(DISTINCT f.customer_id) AS total_customers
        FROM fact_sales f
        JOIN dim_region r ON f.region_id = r.region_id
        GROUP BY r.country
        ORDER BY total_revenue DESC
    """)

    try:
        results = db.execute(query).mappings().all()
        return {"data": [dict(row) for row in results]}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve regional performance."
        )


@router.get("/top-products")
def get_top_products(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Return the highest-revenue products."""

    if not 1 <= limit <= 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100."
        )

    query = text("""
        SELECT
            p.stock_code,
            p.description,
            SUM(f.quantity) AS units_sold,
            SUM(f.revenue) AS total_revenue
        FROM fact_sales f
        JOIN dim_product p ON f.stock_code = p.stock_code
        GROUP BY p.stock_code, p.description
        ORDER BY total_revenue DESC
        LIMIT :limit
    """)

    try:
        results = db.execute(
            query, {"limit": limit}
        ).mappings().all()
        return {"data": [dict(row) for row in results]}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve top products."
        )


@router.get("/customer-segments")
def get_customer_segments(db: Session = Depends(get_db)):
    """Return customer distribution by RFM segment."""

    query = text("""
        SELECT
            rfm_segment,
            COUNT(*) AS customer_count,
            ROUND(AVG(monetary), 2) AS average_monetary_value
        FROM rfm_analysis
        GROUP BY rfm_segment
        ORDER BY customer_count DESC
    """)

    try:
        results = db.execute(query).mappings().all()
        return {"data": [dict(row) for row in results]}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve customer segments."
        )
