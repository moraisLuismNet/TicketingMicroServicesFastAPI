from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.schemas.auth_schemas import LoginRequest, RegisterRequest
from src.services.auth_service import AuthService


class AuthController:
    async def register(self, request: RegisterRequest, db: AsyncSession):
        service = AuthService(db)
        try:
            return await service.register(request)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def login(self, request: LoginRequest, db: AsyncSession):
        service = AuthService(db)
        try:
            return await service.login(request)
        except Exception as e:
            raise HTTPException(status_code=401, detail=str(e))
