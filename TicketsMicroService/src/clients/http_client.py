import httpx


class ExternalServiceClient:
    def __init__(self, base_url: str, internal_key: str = ""):
        self.base_url = base_url.rstrip("/")
        self.internal_key = internal_key

    def _headers(self) -> dict:
        headers = {}
        if self.internal_key:
            headers["X-Internal-Key"] = self.internal_key
        return headers

    async def get(self, endpoint: str, params: dict = None) -> dict:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                f"{self.base_url}{endpoint}",
                params=params,
                headers=self._headers(),
            )
            response.raise_for_status()
            return response.json()

    async def post(self, endpoint: str, data: dict) -> dict:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{self.base_url}{endpoint}",
                json=data,
                headers=self._headers(),
            )
            response.raise_for_status()
            return response.json()
