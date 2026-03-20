from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.dataset import Dataset
from app.models.resource import Resource

class DatasetRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, page: int = 1, limit: int = 20, theme_name: str | None = None, search: str | None = None):
        from app.models.theme import Theme

        stmt = select(Dataset).options(selectinload(Dataset.resources))
        count_stmt = select(func.count()).select_from(Dataset)

        if theme_name:
            stmt = stmt.join(Theme, Dataset.theme_id == Theme.id).where(Theme.name == theme_name)
            count_stmt = count_stmt.join(Theme, Dataset.theme_id == Theme.id).where(Theme.name == theme_name)

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where((Dataset.title.ilike(pattern)) | (Dataset.name.ilike(pattern)))
            count_stmt = count_stmt.where((Dataset.title.ilike(pattern)) | (Dataset.name.ilike(pattern)))

        stmt = stmt.order_by(Dataset.metadata_modified.desc().nullslast(), Dataset.title.asc()).offset((page - 1) * limit).limit(limit)
        items = self.db.execute(stmt).scalars().unique().all()
        total = self.db.execute(count_stmt).scalar_one()
        return items, total

    def get_by_name(self, name: str):
        stmt = select(Dataset).options(selectinload(Dataset.resources)).where(Dataset.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def upsert(self, payload: dict) -> Dataset:
        dataset = self.db.execute(select(Dataset).where(Dataset.ckan_id == payload["ckan_id"])).scalar_one_or_none()
        if not dataset:
            dataset = Dataset(**payload)
            self.db.add(dataset)
        else:
            for key, value in payload.items():
                setattr(dataset, key, value)
        self.db.flush()
        return dataset

    def list(
    self,
    page: int = 1,
    limit: int = 20,
    theme_name: str | None = None,
    search: str | None = None,
    organization: str | None = None,
    format: str | None = None,
    tag: str | None = None,
    sort: str | None = None,):
        query = self.db.query(Dataset)

        # 🔍 search (name)
        if search:
            query = query.filter(Dataset.name.ilike(f"%{search}%"))

        # 🎯 theme
        if theme_name:
            query = query.filter(Dataset.theme.ilike(f"%{theme_name}%"))

        # 🏢 organization
        if organization:
            query = query.filter(Dataset.organization.ilike(f"%{organization}%"))

        # 🏷️ tag
        if tag:
            query = query.filter(Dataset.tags.ilike(f"%{tag}%"))

        # 📦 format
        if format:
            query = (
                query.join(Dataset.resources)
                .filter(Resource.format.ilike(f"%{format}%"))
                .distinct()
            )

        # -----------------------------
        # 🔥 SORTING (IMPORTANT ici)
        # -----------------------------
        if sort:
            desc = sort.startswith("-")
            field = sort[1:] if desc else sort

            sortable_fields = {
                "name": Dataset.name,
                "theme": Dataset.theme,
                "organization": Dataset.organization,
                "created_at": Dataset.created_at,
            }

            column = sortable_fields.get(field)

            if column is not None:
                query = query.order_by(column.desc() if desc else column.asc())

        # ✅ COUNT avant pagination
        total = query.count()

        # ⚠️ sécurité pagination
        page = max(page, 1)
        limit = max(limit, 1)

        items = (
            query
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        return items, total