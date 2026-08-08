from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.auth_controller import AuthController
from src.api.dependencies.database import get_db
from src.domain.schemas.auth_schemas import AuthResponse, LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=AuthResponse, status_code=200)
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    return await AuthController().register(request, db)


@router.post("/login", response_model=AuthResponse, status_code=200)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    return await AuthController().login(request, db)
