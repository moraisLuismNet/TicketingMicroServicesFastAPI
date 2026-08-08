from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.schemas.internal_schemas import CreateAuditLogInternalRequest
from src.services.audit_log_service import AuditLogService


class AuditLogController:
    async def get_all(self, page: int, page_size: int, db: AsyncSession):
        service = AuditLogService(db)
        try:
            return await service.get_all_logs(page, page_size)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def get_by_record(
        self, entity_name: str, record_id: int, db: AsyncSession
    ):
        service = AuditLogService(db)
        try:
            return await service.get_logs_by_record(entity_name, record_id)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def internal_create(
        self, request: CreateAuditLogInternalRequest, db: AsyncSession
    ):
        service = AuditLogService(db)
        try:
            await service.log(
                request.userId,
                request.action,
                request.entityName,
                request.recordId,
                request.oldValues,
                request.newValues,
            )
            return {"success": True}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
