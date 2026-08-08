from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.notification_controller import NotificationController
from src.api.dependencies.auth import get_current_user, require_roles
from src.api.dependencies.database import get_db
from src.domain.enums import UserRole

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/my")
async def get_my_notifications(
    page: int = Query(1),
    pageSize: int = Query(10),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await NotificationController().my(user, page, pageSize, db)


@router.get(
    "/all",
    dependencies=[Depends(require_roles(UserRole.Admin))],
)
async def get_all_notifications(
    page: int = Query(1),
    pageSize: int = Query(10),
    db: AsyncSession = Depends(get_db),
):
    return await NotificationController().all(page, pageSize, db)


@router.patch("/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await NotificationController().mark_read(notification_id, user, db)
