"""Main API router"""

from fastapi import APIRouter
from app.api.routes import query, comparison, learning, health

api_router = APIRouter()

# Include all route modules
api_router.include_router(health.router, tags=["health"])
api_router.include_router(query.router, prefix="/query", tags=["query"])
api_router.include_router(comparison.router, prefix="/comparison", tags=["comparison"])
api_router.include_router(learning.router, prefix="/learning", tags=["learning"])
