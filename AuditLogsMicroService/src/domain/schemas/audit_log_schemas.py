from datetime import datetime

from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    id: int
    createdAt: datetime
    updatedAt: datetime
    entityName: str
    action: str
    recordId: int
    oldValues: str
    newValues: str
    userId: int
