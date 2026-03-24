"""
API Routes Registration
"""

from fastapi import APIRouter
from app.api.v1 import query, documents, feedback, health, analytics

api_router = APIRouter()

# Include v1 routes
api_router.include_router(query.router, prefix="/query", tags=["Query"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
