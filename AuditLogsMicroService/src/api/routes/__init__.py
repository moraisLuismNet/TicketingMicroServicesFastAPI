from fastapi import APIRouter

from src.api.routes import audit_log_routes, internal_routes

api_router = APIRouter()
api_router.include_router(audit_log_routes.router)

internal_router = APIRouter()
internal_router.include_router(internal_routes.internal_router)

__all__ = ["api_router", "internal_router"]
