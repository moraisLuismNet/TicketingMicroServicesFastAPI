from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from src.clients.users_client import UsersServiceClient
from src.core.helpers.model_utils import iso
from src.domain.models.notification import Notification
from src.domain.repositories.notification_repository import NotificationRepository
from src.services.email_service import EmailService


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = NotificationRepository(db)
        self.email_service = EmailService()
        self.users_client = UsersServiceClient()

    async def notify(
        self,
        user_id: int,
        title: str,
        message: str,
        send_email: bool = True,
        email_payload: dict = None,
    ) -> Notification:
        notification = Notification(
            userId=user_id,
            title=title,
            message=message,
            status="Pending",
        )

        saved_notification = await self.repository.add(notification)

        if send_email and email_payload:
            try:
                await self.email_service.send_direct(
                    email_payload["to"],
                    email_payload["name"],
                    email_payload["subject"],
                    email_payload["html"],
                )
                saved_notification.status = "Sent"
            except Exception as e:
                saved_notification.status = "Failed"
                saved_notification.errorMessage = str(e)
        else:
            saved_notification.status = "Logged"

        await self.repository.add(saved_notification)
        return saved_notification

    async def get_my_notifications(
        self, user_id: int, page: int = 1, page_size: int = 10
    ) -> dict:
        notifications, total = await self.repository.get_by_user(
            user_id, page, page_size
        )
        return {
            "data": await self._map_with_users(notifications),
            "total": total,
        }

    async def get_all_notifications(
        self, page: int = 1, page_size: int = 10
    ) -> dict:
        notifications, total = await self.repository.get_all(page, page_size)
        return {
            "data": await self._map_with_users(notifications),
            "total": total,
        }

    async def _map_with_users(self, notifications: list[Notification]) -> list[dict]:
        user_ids = list({n.userId for n in notifications})
        users = {}
        try:
            fetched = await self.users_client.get_users_batch(user_ids)
            users = {u["id"]: u for u in fetched}
        except Exception:
            pass
        return [self.map_notification_with_user(n, users) for n in notifications]

    @staticmethod
    def map_notification_with_user(
        notification: Notification, users: dict
    ) -> dict:
        data = NotificationService.map_notification(notification)
        user = users.get(notification.userId)
        data["userName"] = user["fullName"] if user else None
        return data

    async def mark_read(self, user_id: int, notification_id: int) -> Notification:
        notification = await self.repository.get_by_user_and_id(
            user_id, notification_id
        )
        if not notification:
            raise Exception("Notification not found")

        if not notification.isRead:
            notification.isRead = True
            notification.readAt = datetime.utcnow()
            await self.repository.add(notification)
        return notification

    @staticmethod
    def map_notification(notification: Notification) -> dict:
        return {
            "id": notification.id,
            "userId": notification.userId,
            "title": notification.title,
            "message": notification.message,
            "isRead": notification.isRead,
            "readAt": iso(notification.readAt),
            "status": notification.status,
            "errorMessage": notification.errorMessage,
            "createdAt": iso(notification.createdAt),
            "updatedAt": iso(notification.updatedAt),
        }
