import logging

from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from routes.dataset_routes import router as dataset_router
from database import check_database_connection, DB_NAME


logger = logging.getLogger(__name__)


# Initialize FastAPI application
app = FastAPI(
    title="DataMind AI",
    description="AI-powered Data Analytics and Machine Learning Platform",
    version="0.1.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
        "auto_configure": False
    }
)


# Register dataset API routes
app.include_router(dataset_router)


# Home endpoint
@app.get("/")
def home():
    return {
        "application": "DataMind AI",
        "version": "0.1.0",
        "status": "running",
        "message": "Welcome to DataMind AI"
    }


# Application health endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Database health endpoint
@app.get("/health/database")
def database_health_check():
    try:
        check_database_connection()

        return {
            "database": DB_NAME,
            "status": "connected"
        }

    except SQLAlchemyError:
        logger.error("Database connection check failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
