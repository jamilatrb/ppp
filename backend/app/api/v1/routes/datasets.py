from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.dataset_repository import DatasetRepository
from app.schemas.dataset import DatasetDetailsOut, DatasetOut

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.get("", response_model=list[DatasetOut])
def list_datasets(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),

    theme: str | None = None,
    search: str | None = None,
    organization: str | None = None,
    format: str | None = None,
    tag: str | None = None,
    sort: str | None = None,  # ✅ NEW

    db: Session = Depends(get_db),
):
    items, _ = DatasetRepository(db).list(
        page=page,
        limit=limit,
        theme_name=theme,
        search=search,
        organization=organization,
        format=format,
        tag=tag,
        sort=sort,  # ✅ NEW
    )
    return items
@router.get("/{dataset_name}", response_model=DatasetDetailsOut)
def get_dataset(dataset_name: str, db: Session = Depends(get_db)):
    dataset = DatasetRepository(db).get_by_name(dataset_name)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset