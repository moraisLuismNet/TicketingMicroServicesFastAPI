import httpx

from src.core.config.settings import settings
from src.core.helpers.model_utils import to_json


class AuditLogsClient:
    def __init__(self):
        self.base_url = settings.AUDIT_LOGS_SERVICE_URL.rstrip("/")
        self.internal_key = settings.INTERNAL_API_KEY

    async def log(
        self,
        user_id: int,
        action: str,
        entity_name: str,
        record_id: int,
        old_values=None,
        new_values=None,
    ) -> None:
        payload = {
            "userId": user_id,
            "action": action,
            "entityName": entity_name,
            "recordId": record_id,
            "oldValues": to_json(old_values),
            "newValues": to_json(new_values),
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{self.base_url}/api/internal/audit-logs",
                json=payload,
                headers={"X-Internal-Key": self.internal_key},
            )
            response.raise_for_status()
