from src.clients.http_client import ExternalServiceClient
from src.core.config.settings import settings


class UsersServiceClient(ExternalServiceClient):
    def __init__(self):
        super().__init__(settings.USERS_SERVICE_URL, settings.INTERNAL_API_KEY)

    async def get_user(self, user_id: int) -> dict:
        return await self.get(f"/api/internal/users/{user_id}")

    async def get_users_batch(self, user_ids: list[int]) -> list:
        if not user_ids:
            return []
        return await self.post("/api/internal/users/batch", {"ids": list(user_ids)})

    async def get_agents(self, is_active: bool = True) -> list:
        return await self.get(
            "/api/internal/users", params={"role": 1, "is_active": is_active}
        )
