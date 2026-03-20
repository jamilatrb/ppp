import json

from sqlalchemy.orm import Session

from app.models.theme import Theme
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.resource_repository import ResourceRepository
from app.services.ckan.package_service import PackageService


async def sync_datasets_for_theme(db: Session, theme: Theme) -> dict:
    package_service = PackageService()
    dataset_repo = DatasetRepository(db)
    resource_repo = ResourceRepository(db)

    packages = await package_service.fetch_packages_by_group(theme.name)

    synced_datasets = 0
    synced_resources = 0

    for pkg in packages:
        dataset = dataset_repo.upsert(
            {
                "ckan_id": pkg.get("id"),
                "name": pkg.get("name"),
                "title": pkg.get("title") or pkg.get("name"),
                "notes": pkg.get("notes"),
                "author": pkg.get("author"),
                "owner_org": pkg.get("owner_org"),
                "state": pkg.get("state"),
                "metadata_created": pkg.get("metadata_created"),
                "metadata_modified": pkg.get("metadata_modified"),
                "tags_json": json.dumps(pkg.get("tags", []), ensure_ascii=False),
                "extras_json": json.dumps(pkg.get("extras", []), ensure_ascii=False),
                "theme_id": theme.id,
            }
        )
        synced_datasets += 1

        for res in pkg.get("resources", []):
            resource_repo.upsert(
                {
                    "ckan_id": res.get("id"),
                    "dataset_id": dataset.id,
                    "name": res.get("name") or res.get("id"),
                    "description": res.get("description"),
                    "format": res.get("format"),
                    "mimetype": res.get("mimetype"),
                    "url": res.get("url"),
                    "download_url": res.get("url"),
                    "datastore_active": bool(res.get("datastore_active", False)),
                    "size": res.get("size") if isinstance(res.get("size"), int) else None,
                    "last_modified": res.get("last_modified"),
                }
            )
            synced_resources += 1

    db.commit()
    return {
        "theme": theme.name,
        "synced_datasets": synced_datasets,
        "synced_resources": synced_resources,
    }