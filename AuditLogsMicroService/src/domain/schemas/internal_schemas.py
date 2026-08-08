from pydantic import BaseModel


class CreateAuditLogInternalRequest(BaseModel):
    userId: int
    action: str
    entityName: str
    recordId: int
    oldValues: str = ""
    newValues: str = ""
