from src.clients.http_client import ExternalServiceClient
from src.core.config.settings import settings


class NotificationsServiceClient(ExternalServiceClient):
    def __init__(self):
        super().__init__(settings.NOTIFICATIONS_SERVICE_URL, settings.INTERNAL_API_KEY)

    async def notify(
        self,
        user_id: int,
        title: str,
        message: str,
        send_email: bool = True,
        email_payload: dict = None,
    ) -> dict:
        return await self.post(
            "/api/internal/notifications",
            {
                "userId": user_id,
                "title": title,
                "message": message,
                "sendEmail": send_email,
                "emailPayload": email_payload,
            },
        )
