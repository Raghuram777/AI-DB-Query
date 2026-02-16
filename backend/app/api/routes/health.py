"""Health check endpoints"""

from fastapi import APIRouter
from app.schemas import HealthCheckResponse
from app.core.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns basic API status and version information
    """
    return HealthCheckResponse(
        status="healthy",
        version=settings.VERSION
    )


@router.get("/")
async def root():
    """
    Root endpoint
    
    Returns welcome message with API information
    """
    return {
        "message": "AI Database Query Optimizer API",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/health"
    }
