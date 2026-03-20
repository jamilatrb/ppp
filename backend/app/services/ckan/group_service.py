from app.services.ckan.client import CKANClient


class GroupService:
    def __init__(self):
        self.client = CKANClient()

    async def fetch_groups(self) -> list[dict]:
        data = await self.client.get("group_list", {"all_fields": True})
        return data.get("result", [])