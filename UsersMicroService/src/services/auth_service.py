from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security.jwt import create_access_token, get_password_hash, verify_password
from src.domain.enums import UserRole
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = UserRepository(db)

    async def register(self, request) -> dict:
        existing_user = await self.repository.get_by_email(request.email)
        if existing_user:
            raise Exception("User with this email already exists")

        password_hash = get_password_hash(request.password)

        role = request.role if request.role is not None else UserRole.Customer

        user = User(
            username=request.username,
            email=request.email,
            passwordHash=password_hash,
            fullName=request.fullName,
            role=int(role),
            isActive=True,
        )

        await self.repository.add(user)

        token = self._generate_token(user)

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "fullName": user.fullName,
            "role": int(user.role),
            "token": token,
        }

    async def login(self, request) -> dict:
        user = await self.repository.get_by_email(request.email)
        if not user or not user.isActive:
            raise Exception("Invalid credentials")

        if not verify_password(request.password, user.passwordHash):
            raise Exception("Invalid credentials")

        token = self._generate_token(user)

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "fullName": user.fullName,
            "role": int(user.role),
            "token": token,
        }

    def _generate_token(self, user: User) -> str:
        return create_access_token(
            {"id": user.id, "email": user.email, "role": int(user.role)}
        )
