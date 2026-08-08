from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.internal_controller import InternalUserController
from src.api.dependencies.auth import require_internal_key
from src.api.dependencies.database import get_db
from src.domain.enums import UserRole
from src.domain.schemas.internal_schemas import UsersBatchRequest

internal_router = APIRouter(
    prefix="/internal/users",
    tags=["Internal"],
    include_in_schema=False,
    dependencies=[Depends(require_internal_key)],
)


@internal_router.get("/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    return await InternalUserController().get_by_id(user_id, db)


@internal_router.post("/batch")
async def get_users_batch(
    request: UsersBatchRequest,
    db: AsyncSession = Depends(get_db),
):
    return await InternalUserController().get_by_ids(request, db)


@internal_router.get("")
async def get_all_users(
    role: Optional[UserRole] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await InternalUserController().get_all(role, is_active, db)
