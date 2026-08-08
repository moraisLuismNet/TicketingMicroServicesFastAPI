from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.enums import UserRole
from src.domain.schemas.internal_schemas import UsersBatchRequest
from src.services.user_service import UserService


class InternalUserController:
    async def get_by_id(self, user_id: int, db: AsyncSession):
        service = UserService(db)
        try:
            user = await service.get_user_by_id(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            return UserService.to_response(user)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def get_by_ids(self, request: UsersBatchRequest, db: AsyncSession):
        service = UserService(db)
        try:
            users = await service.get_users_by_ids(request.ids)
            return [UserService.to_response(u) for u in users]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def get_all(
        self, role, is_active, db: AsyncSession
    ):
        service = UserService(db)
        try:
            users = await service.get_all_users(role=role, is_active=is_active)
            return [UserService.to_response(u) for u in users]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
