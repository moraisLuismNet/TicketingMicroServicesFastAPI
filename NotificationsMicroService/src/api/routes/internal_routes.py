from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.notification_controller import NotificationController
from src.api.dependencies.auth import require_internal_key
from src.api.dependencies.database import get_db
from src.domain.schemas.internal_schemas import CreateNotificationInternalRequest

internal_router = APIRouter(
    prefix="/internal/notifications",
    tags=["Internal"],
    include_in_schema=False,
    dependencies=[Depends(require_internal_key)],
)


@internal_router.post("")
async def create_notification(
    request: CreateNotificationInternalRequest,
    db: AsyncSession = Depends(get_db),
):
    return await NotificationController().internal_create(request, db)
