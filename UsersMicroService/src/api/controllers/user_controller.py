from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.enums import UserRole
from src.domain.schemas.user_schemas import UpdateUserRequest
from src.services.user_service import UserService


class UserController:
    async def get_me(self, user: dict, db: AsyncSession):
        service = UserService(db)
        try:
            result = await service.get_user_by_id(user["id"])
            if not result:
                raise HTTPException(status_code=404, detail="User not found")
            return UserService.to_response(result)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def update_me(
        self, request: UpdateUserRequest, user: dict, db: AsyncSession
    ):
        service = UserService(db)
        try:
            if request.role is not None and user.get("role") != int(UserRole.Admin):
                request.role = None
            result = await service.update_user(user["id"], request)
            return UserService.to_response(result)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def get_by_id(self, user_id: int, db: AsyncSession):
        service = UserService(db)
        try:
            result = await service.get_user_by_id(user_id)
            if not result:
                raise HTTPException(status_code=404, detail="User not found")
            return UserService.to_response(result)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def get_all(self, role, db: AsyncSession):
        service = UserService(db)
        try:
            users = await service.get_all_users(role=role)
            return [UserService.to_response(u) for u in users]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def update(self, user_id: int, request: UpdateUserRequest, db: AsyncSession):
        service = UserService(db)
        try:
            result = await service.update_user(user_id, request)
            return UserService.to_response(result)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
