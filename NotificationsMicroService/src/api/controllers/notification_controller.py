from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.schemas.internal_schemas import CreateNotificationInternalRequest
from src.services.notification_service import NotificationService


class NotificationController:
    async def my(
        self, user: dict, page: int, page_size: int, db: AsyncSession
    ):
        service = NotificationService(db)
        try:
            return await service.get_my_notifications(user["id"], page, page_size)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def all(
        self, page: int, page_size: int, db: AsyncSession
    ):
        service = NotificationService(db)
        try:
            return await service.get_all_notifications(page, page_size)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def mark_read(
        self, notification_id: int, user: dict, db: AsyncSession
    ):
        service = NotificationService(db)
        try:
            notification = await service.mark_read(user["id"], notification_id)
            return NotificationService.map_notification(notification)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def internal_create(
        self, request: CreateNotificationInternalRequest, db: AsyncSession
    ):
        service = NotificationService(db)
        try:
            notification = await service.notify(
                request.userId,
                request.title,
                request.message,
                request.sendEmail,
                request.emailPayload,
            )
            return {"success": True, "id": notification.id}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
