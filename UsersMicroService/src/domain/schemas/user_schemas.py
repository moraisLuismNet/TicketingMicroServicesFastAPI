from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

from src.domain.enums import UserRole


class UpdateUserRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    fullName: Optional[str] = None
    role: Optional[UserRole] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    fullName: str
    role: UserRole
    isActive: bool
    createdAt: datetime
    updatedAt: datetime
