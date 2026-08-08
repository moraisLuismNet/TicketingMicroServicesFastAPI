from fastapi import APIRouter

from src.api.routes import auth_routes, internal_routes, user_routes

api_router = APIRouter()
api_router.include_router(auth_routes.router)
api_router.include_router(user_routes.router)

internal_router = APIRouter()
internal_router.include_router(internal_routes.internal_router)

__all__ = ["api_router", "internal_router"]
