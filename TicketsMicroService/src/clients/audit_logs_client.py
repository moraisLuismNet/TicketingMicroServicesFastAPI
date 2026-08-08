from src.clients.http_client import ExternalServiceClient
from src.core.config.settings import settings
from src.core.helpers.model_utils import to_json


class AuditLogsServiceClient(ExternalServiceClient):
    def __init__(self):
        super().__init__(settings.AUDIT_LOGS_SERVICE_URL, settings.INTERNAL_API_KEY)

    async def log(
        self,
        user_id: int,
        action: str,
        entity_name: str,
        record_id: int,
        old_values=None,
        new_values=None,
    ) -> dict:
        return await self.post(
            "/api/internal/audit-logs",
            {
                "userId": user_id,
                "action": action,
                "entityName": entity_name,
                "recordId": record_id,
                "oldValues": to_json(old_values),
                "newValues": to_json(new_values),
            },
        )
