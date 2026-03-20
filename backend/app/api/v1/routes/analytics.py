from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.dataset_repository import DatasetRepository
from app.schemas.analytics import RegionRankingItem, RegionSummaryItem, YearTrendItem

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/regions/{dataset_name}", response_model=list[RegionSummaryItem])
def get_regions_analytics(
    dataset_name: str,
    year: int | None = None,
    db: Session = Depends(get_db),
):
    dataset = DatasetRepository(db).get_by_name(dataset_name)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return AnalyticsRepository(db).get_region_summary(dataset.id, year=year)


@router.get("/trends/{dataset_name}", response_model=list[YearTrendItem])
def get_dataset_trends(
    dataset_name: str,
    region: str | None = None,
    db: Session = Depends(get_db),
):
    dataset = DatasetRepository(db).get_by_name(dataset_name)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return AnalyticsRepository(db).get_year_trend(dataset.id, region=region)


@router.get("/rankings/{dataset_name}", response_model=list[RegionRankingItem])
def get_dataset_rankings(
    dataset_name: str,
    year: int | None = None,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    dataset = DatasetRepository(db).get_by_name(dataset_name)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return AnalyticsRepository(db).get_region_ranking(dataset.id, year=year, limit=limit)