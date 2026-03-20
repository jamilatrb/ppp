from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.raw_data import RawData


class RawDataRepository:
    def __init__(self, db: Session):
        self.db = db

    def replace_for_resource(self, resource_id: int, rows: list[dict]) -> int:
        self.db.execute(delete(RawData).where(RawData.resource_id == resource_id))
        for row in rows:
            self.db.add(RawData(**row))
        self.db.flush()
        return len(rows)

    def count_by_resource(self, resource_id: int) -> int:
        stmt = select(func.count()).select_from(RawData).where(RawData.resource_id == resource_id)
        return self.db.execute(stmt).scalar_one()

    def list_by_dataset(
        self,
        dataset_id: int,
        page: int = 1,
        limit: int = 50,
        region: str | None = None,
        year: int | None = None,
    ):
        stmt = select(RawData).where(RawData.dataset_id == dataset_id)
        count_stmt = select(func.count()).select_from(RawData).where(RawData.dataset_id == dataset_id)

        if region:
            stmt = stmt.where(RawData.region == region)
            count_stmt = count_stmt.where(RawData.region == region)

        if year is not None:
            stmt = stmt.where(RawData.year == year)
            count_stmt = count_stmt.where(RawData.year == year)

        stmt = stmt.order_by(RawData.row_index.asc()).offset((page - 1) * limit).limit(limit)
        items = self.db.execute(stmt).scalars().all()
        total = self.db.execute(count_stmt).scalar_one()
        return items, total