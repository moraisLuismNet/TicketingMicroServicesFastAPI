from typing import Optional

from pydantic import BaseModel


class CreateNotificationInternalRequest(BaseModel):
    userId: int
    title: str
    message: str
    sendEmail: bool = True
    emailPayload: Optional[dict] = None
