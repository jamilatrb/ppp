from app.services.ckan.client import CKANClient


class PackageService:
    def __init__(self):
        self.client = CKANClient()

    async def fetch_packages_by_group(self, group_name: str) -> list[dict]:
        data = await self.client.get(
            "package_search",
            {
                "fq": f"groups:{group_name}",
                "rows": 1000,
                "start": 0,
                "include_private": False,
            },
        )
        result = data.get("result", {})
        return result.get("results", [])