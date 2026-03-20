from sqlalchemy import Float, cast, desc, func, select
from sqlalchemy.orm import Session

from app.models.raw_data import RawData


class AnalyticsRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_region_summary(self, dataset_id: int, year: int | None = None):
        stmt = (
            select(
                RawData.region,
                func.count(RawData.id).label("records_count"),
                func.sum(cast(RawData.indicator_value, Float)).label("total_value"),
                func.avg(cast(RawData.indicator_value, Float)).label("avg_value"),
            )
            .where(RawData.dataset_id == dataset_id)
            .where(RawData.region.is_not(None))
            .group_by(RawData.region)
            .order_by(desc("total_value"))
        )

        if year is not None:
            stmt = stmt.where(RawData.year == year)

        rows = self.db.execute(stmt).all()
        return [
            {
                "region": row.region,
                "records_count": int(row.records_count or 0),
                "total_value": float(row.total_value or 0),
                "avg_value": float(row.avg_value or 0),
            }
            for row in rows
        ]

    def get_year_trend(self, dataset_id: int, region: str | None = None):
        stmt = (
            select(
                RawData.year,
                func.count(RawData.id).label("records_count"),
                func.sum(cast(RawData.indicator_value, Float)).label("total_value"),
                func.avg(cast(RawData.indicator_value, Float)).label("avg_value"),
            )
            .where(RawData.dataset_id == dataset_id)
            .where(RawData.year.is_not(None))
            .group_by(RawData.year)
            .order_by(RawData.year.asc())
        )

        if region:
            stmt = stmt.where(RawData.region == region)

        rows = self.db.execute(stmt).all()
        return [
            {
                "year": int(row.year),
                "records_count": int(row.records_count or 0),
                "total_value": float(row.total_value or 0),
                "avg_value": float(row.avg_value or 0),
            }
            for row in rows
        ]

    def get_region_ranking(self, dataset_id: int, year: int | None = None, limit: int = 10):
        stmt = (
            select(
                RawData.region,
                func.sum(cast(RawData.indicator_value, Float)).label("score"),
            )
            .where(RawData.dataset_id == dataset_id)
            .where(RawData.region.is_not(None))
            .group_by(RawData.region)
            .order_by(desc("score"))
            .limit(limit)
        )

        if year is not None:
            stmt = stmt.where(RawData.year == year)

        rows = self.db.execute(stmt).all()
        return [
            {
                "rank": index,
                "region": row.region,
                "score": float(row.score or 0),
            }
            for index, row in enumerate(rows, start=1)
        ]