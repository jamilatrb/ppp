from typing import Any

import httpx

from app.core.config import get_settings

settings = get_settings()


class CKANClient:
    def __init__(self):
        self.base_url = settings.CKAN_BASE_URL
        self.timeout = settings.REQUEST_TIMEOUT

    async def get(self, endpoint: str, params: dict | None = None) -> dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params or {})
            response.raise_for_status()
            data = response.json()
            if not data.get("success", False):
                raise ValueError(f"CKAN API error on {endpoint}")
            return data