import httpx

from src.core.config.settings import settings


class UsersServiceClient:
    def __init__(self):
        self.base_url = settings.USERS_SERVICE_URL.rstrip("/")
        self.internal_key = settings.INTERNAL_API_KEY

    def _headers(self) -> dict:
        return {"X-Internal-Key": self.internal_key}

    async def get_users_batch(self, user_ids: list[int]) -> list:
        if not user_ids:
            return []
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{self.base_url}/api/internal/users/batch",
                json={"ids": list(user_ids)},
                headers=self._headers(),
            )
            response.raise_for_status()
            return response.json()
