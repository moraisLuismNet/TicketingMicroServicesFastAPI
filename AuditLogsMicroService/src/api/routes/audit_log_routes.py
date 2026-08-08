from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.audit_log_controller import AuditLogController
from src.api.dependencies.auth import get_current_user, require_roles
from src.api.dependencies.database import get_db
from src.domain.enums import UserRole

router = APIRouter(
    prefix="/audit-logs",
    tags=["AuditLogs"],
    dependencies=[
        Depends(get_current_user),
        Depends(require_roles(UserRole.Admin, UserRole.Agent)),
    ],
)


@router.get("")
async def get_all_logs(
    page: int = Query(1),
    pageSize: int = Query(10),
    db: AsyncSession = Depends(get_db),
):
    return await AuditLogController().get_all(page, pageSize, db)


@router.get("/{entity_name}/{record_id}")
async def get_logs_by_record(
    entity_name: str,
    record_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await AuditLogController().get_by_record(entity_name, record_id, db)
