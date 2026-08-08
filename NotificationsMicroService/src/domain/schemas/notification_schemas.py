from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    id: int
    userId: int
    title: str
    message: str
    isRead: bool
    readAt: Optional[datetime] = None
    status: str
    errorMessage: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
