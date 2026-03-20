from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.raw_data import RawData


class GeographyRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_regions(self, dataset_id: int | None = None):
        stmt = select(RawData.region).where(RawData.region.is_not(None)).distinct().order_by(RawData.region.asc())

        if dataset_id is not None:
            stmt = stmt.where(RawData.dataset_id == dataset_id)

        rows = self.db.execute(stmt).scalars().all()
        return [row for row in rows if row]

    def list_provinces(
        self,
        dataset_id: int | None = None,
        region: str | None = None,
    ):
        stmt = select(RawData.province).where(RawData.province.is_not(None)).distinct().order_by(RawData.province.asc())

        if dataset_id is not None:
            stmt = stmt.where(RawData.dataset_id == dataset_id)

        if region:
            stmt = stmt.where(RawData.region == region)

        rows = self.db.execute(stmt).scalars().all()
        return [row for row in rows if row]

    def list_communes(
        self,
        dataset_id: int | None = None,
        region: str | None = None,
        province: str | None = None,
    ):
        stmt = select(RawData.commune).where(RawData.commune.is_not(None)).distinct().order_by(RawData.commune.asc())

        if dataset_id is not None:
            stmt = stmt.where(RawData.dataset_id == dataset_id)

        if region:
            stmt = stmt.where(RawData.region == region)

        if province:
            stmt = stmt.where(RawData.province == province)

        rows = self.db.execute(stmt).scalars().all()
        return [row for row in rows if row]