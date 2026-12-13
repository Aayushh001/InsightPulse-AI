
from fastapi import FastAPI, HTTPException

from backend.app.core.database import check_database_connection

from backend.app.api.ai import router as ai_router

from backend.app.api.analytics import router as analytics_router

app = FastAPI(
    title="InsightPulse AI",
    description="AI-powered Business Intelligence and Decision Platform",
    version="1.0.0"
)
app.include_router(ai_router)
app.include_router(analytics_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to InsightPulse AI",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "InsightPulse AI",
        "version": "1.0.0"
    }


@app.get("/health/db")
def database_health():
    if not check_database_connection():
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database connection failed"
        )

    return {
        "status": "connected",
        "database": "PostgreSQL",
        "application": "InsightPulse AI"
    }
