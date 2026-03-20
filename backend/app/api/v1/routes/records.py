from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.raw_data_repository import RawDataRepository
from app.schemas.records import RawDataListResponse

router = APIRouter(prefix="/records", tags=["Records"])


@router.get("/{dataset_name}", response_model=RawDataListResponse)
def get_dataset_records(
    dataset_name: str,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    region: str | None = None,
    year: int | None = None,
    db: Session = Depends(get_db),
):
    dataset = DatasetRepository(db).get_by_name(dataset_name)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    items, total = RawDataRepository(db).list_by_dataset(
        dataset_id=dataset.id,
        page=page,
        limit=limit,
        region=region,
        year=year,
    )
    return {"total": total, "page": page, "limit": limit, "items": items}