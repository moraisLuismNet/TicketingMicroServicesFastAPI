from fastapi import APIRouter

from src.api.routes import ticket_routes

api_router = APIRouter()
api_router.include_router(ticket_routes.router)

__all__ = ["api_router"]
