from sqlalchemy.orm import Session

from app.repositories.theme_repository import ThemeRepository
from app.services.ckan.group_service import GroupService


async def sync_themes(db: Session) -> dict:
    repo = ThemeRepository(db)
    service = GroupService()
    groups = await service.fetch_groups()

    synced = 0
    for item in groups:
        repo.upsert(
            {
                "ckan_id": item.get("id") or item.get("name"),
                "name": item.get("name"),
                "title": item.get("title") or item.get("display_name") or item.get("name"),
                "description": item.get("description"),
                "image_url": item.get("image_display_url"),
                "package_count": item.get("package_count", 0),
                "is_active": True,
            }
        )
        synced += 1

    db.commit()
    return {"synced_themes": synced}