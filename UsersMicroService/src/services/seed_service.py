from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security.jwt import get_password_hash
from src.domain.enums import UserRole
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepository

SEED_USERS = [
    {
        "username": "luism.desarrollo",
        "email": "luism.desarrollo@gmail.com",
        "fullName": "luism.desarrollo",
        "password": "123456",
        "role": UserRole.Admin,
    },
    {
        "username": "LuismDev",
        "email": "morais.luism.dev@gmail.com",
        "fullName": "LuismDev",
        "password": "123456",
        "role": UserRole.Agent,
    },
    {
        "username": "LuisM",
        "email": "morais.luism.net@gmail.com",
        "fullName": "LuisM",
        "password": "12345678",
        "role": UserRole.Customer,
    },
]


class SeedService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = UserRepository(db)

    async def seed(self) -> tuple:
        created = 0
        updated = 0
        for data in SEED_USERS:
            existing = await self.repository.get_by_username(data["username"])
            password_hash = get_password_hash(data["password"])
            if existing:
                existing.email = data["email"]
                existing.fullName = data["fullName"]
                existing.passwordHash = password_hash
                existing.role = int(data["role"])
                existing.isActive = True
                await self.repository.add(existing)
                updated += 1
            else:
                user = User(
                    username=data["username"],
                    email=data["email"],
                    passwordHash=password_hash,
                    fullName=data["fullName"],
                    role=int(data["role"]),
                    isActive=True,
                )
                await self.repository.add(user)
                created += 1
        return created, updated
