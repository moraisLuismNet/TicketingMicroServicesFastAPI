from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers.audit_log_controller import AuditLogController
from src.api.dependencies.auth import require_internal_key
from src.api.dependencies.database import get_db
from src.domain.schemas.internal_schemas import CreateAuditLogInternalRequest

internal_router = APIRouter(
    prefix="/internal/audit-logs",
    tags=["Internal"],
    include_in_schema=False,
    dependencies=[Depends(require_internal_key)],
)


@internal_router.post("")
async def create_log(
    request: CreateAuditLogInternalRequest,
    db: AsyncSession = Depends(get_db),
):
    return await AuditLogController().internal_create(request, db)
