"""Main API router assembly."""

from fastapi import APIRouter

from urlshortener.routes.analytics import router as analytics_router
from urlshortener.routes.urls import router as urls_router

api_router = APIRouter()

api_router.include_router(urls_router, prefix="/urls", tags=["urls"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
