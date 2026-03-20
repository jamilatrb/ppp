from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.services.indicator_service import IndicatorService
from app.schemas.indicator import (
    FiltersOut,
    SummaryOut,
    ThemeCount,
    SearchResultsOut,
)
router = APIRouter(prefix="/indicators", tags=["Indicators"])


@router.get("/filters", response_model=FiltersOut)
def get_filters(db: Session = Depends(get_db)):
    return IndicatorService(db).get_filters()


@router.get("/summary", response_model=SummaryOut)
def get_summary(db: Session = Depends(get_db)):
    return IndicatorService(db).get_summary()


@router.get("/by-theme", response_model=list[ThemeCount])
def get_by_theme(db: Session = Depends(get_db)):
    return IndicatorService(db).get_datasets_by_theme()

@router.get("/search", response_model=SearchResultsOut)
def search_datasets(
    q: str = Query(..., min_length=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return IndicatorService(db).search_datasets(query=q, limit=limit)