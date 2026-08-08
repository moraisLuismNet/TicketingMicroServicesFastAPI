from sqlalchemy.ext.asyncio import AsyncSession

from src.core.helpers.model_utils import iso, to_json
from src.domain.models.audit_log import AuditLog
from src.domain.repositories.audit_log_repository import AuditLogRepository


class AuditLogService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = AuditLogRepository(db)

    async def log(
        self,
        user_id: int,
        action: str,
        entity_name: str,
        record_id: int,
        old_values=None,
        new_values=None,
    ) -> None:
        log_entry = AuditLog(
            userId=user_id,
            action=action,
            entityName=entity_name,
            recordId=record_id,
            oldValues=to_json(old_values),
            newValues=to_json(new_values),
        )
        await self.repository.add(log_entry)

    async def get_all_logs(self, page: int = 1, page_size: int = 10):
        logs, total = await self.repository.get_all(page, page_size)
        return {"data": [self.map_log(log) for log in logs], "total": total}

    async def get_logs_by_record(self, entity_name: str, record_id: int):
        logs = await self.repository.get_by_record(entity_name, record_id)
        return [self.map_log(log) for log in logs]

    def map_log(self, log: AuditLog) -> dict:
        return {
            "id": log.id,
            "createdAt": iso(log.createdAt),
            "updatedAt": iso(log.updatedAt),
            "entityName": log.entityName,
            "action": log.action,
            "recordId": log.recordId,
            "oldValues": log.oldValues,
            "newValues": log.newValues,
            "userId": log.userId,
        }
