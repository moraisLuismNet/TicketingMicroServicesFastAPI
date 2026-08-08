from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.audit_log import AuditLog
from src.domain.repositories.base_repository import BaseRepository


class AuditLogRepository(BaseRepository):
    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def add(self, audit_log: AuditLog) -> AuditLog:
        return await super().add(audit_log)

    async def get_all(self, page: int, page_size: int):
        stmt = (
            select(AuditLog)
            .order_by(AuditLog.createdAt.desc())
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        result = await self.db.execute(stmt)
        logs = list(result.scalars().all())
        count_result = await self.db.execute(select(func.count()).select_from(AuditLog))
        total = count_result.scalar_one()
        return logs, total

    async def get_by_record(self, entity_name: str, record_id: int):
        stmt = (
            select(AuditLog)
            .where(AuditLog.entityName == entity_name, AuditLog.recordId == record_id)
            .order_by(AuditLog.createdAt.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
