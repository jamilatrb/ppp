from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.theme import Theme


class ThemeRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, page: int = 1, limit: int = 20, search: str | None = None):
        stmt = select(Theme)
        count_stmt = select(func.count()).select_from(Theme)

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where((Theme.name.ilike(pattern)) | (Theme.title.ilike(pattern)))
            count_stmt = count_stmt.where((Theme.name.ilike(pattern)) | (Theme.title.ilike(pattern)))

        stmt = stmt.order_by(Theme.title.asc().nullslast(), Theme.name.asc()).offset((page - 1) * limit).limit(limit)
        items = self.db.execute(stmt).scalars().all()
        total = self.db.execute(count_stmt).scalar_one()
        return items, total

    def get_by_name(self, name: str):
        return self.db.execute(select(Theme).where(Theme.name == name)).scalar_one_or_none()

    def upsert(self, payload: dict) -> Theme:
        theme = self.db.execute(select(Theme).where(Theme.ckan_id == payload["ckan_id"])).scalar_one_or_none()
        if not theme:
            theme = Theme(**payload)
            self.db.add(theme)
        else:
            for key, value in payload.items():
                setattr(theme, key, value)
        self.db.flush()
        return theme