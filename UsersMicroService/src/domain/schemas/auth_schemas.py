from typing import Optional

from pydantic import BaseModel, EmailStr

from src.domain.enums import UserRole


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    fullName: str
    role: Optional[UserRole] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    fullName: str
    role: UserRole
    token: str


class RegisterResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    fullName: str
    role: UserRole
    token: str
