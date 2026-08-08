from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.user_controller import UserController
from src.api.dependencies.auth import get_current_user, require_roles
from src.api.dependencies.database import get_db
from src.domain.enums import UserRole
from src.domain.schemas.user_schemas import UpdateUserRequest

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/me")
async def get_me(
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await UserController().get_me(user, db)


@router.put("/me")
async def update_me(
    request: UpdateUserRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await UserController().update_me(request, user, db)


@router.get("", dependencies=[Depends(require_roles(UserRole.Admin, UserRole.Agent))])
async def get_all_users(
    role: Optional[UserRole] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await UserController().get_all(role, db)


@router.get("/{user_id}")
async def get_user_by_id(user_id: int, db: AsyncSession = Depends(get_db)):
    return await UserController().get_by_id(user_id, db)


@router.put(
    "/{user_id}",
    dependencies=[Depends(require_roles(UserRole.Admin))],
)
async def update_user(
    user_id: int,
    request: UpdateUserRequest,
    db: AsyncSession = Depends(get_db),
):
    return await UserController().update(user_id, request, db)
