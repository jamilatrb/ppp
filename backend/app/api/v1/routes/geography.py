from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.geography_repository import GeographyRepository
from app.schemas.geography import GeographyListResponse

router = APIRouter(prefix="/geography", tags=["Geography"])


@router.get("/regions", response_model=GeographyListResponse)
def get_regions(
    dataset: str | None = Query(None),
    db: Session = Depends(get_db),
):
    dataset_obj = None
    if dataset:
        dataset_obj = DatasetRepository(db).get_by_name(dataset)
        if not dataset_obj:
            raise HTTPException(status_code=404, detail="Dataset not found")

    items = GeographyRepository(db).list_regions(dataset_id=dataset_obj.id if dataset_obj else None)
    return {"items": items}


@router.get("/provinces", response_model=GeographyListResponse)
def get_provinces(
    dataset: str | None = Query(None),
    region: str | None = Query(None),
    db: Session = Depends(get_db),
):
    dataset_obj = None
    if dataset:
        dataset_obj = DatasetRepository(db).get_by_name(dataset)
        if not dataset_obj:
            raise HTTPException(status_code=404, detail="Dataset not found")

    items = GeographyRepository(db).list_provinces(
        dataset_id=dataset_obj.id if dataset_obj else None,
        region=region,
    )
    return {"items": items}


@router.get("/communes", response_model=GeographyListResponse)
def get_communes(
    dataset: str | None = Query(None),
    region: str | None = Query(None),
    province: str | None = Query(None),
    db: Session = Depends(get_db),
):
    dataset_obj = None
    if dataset:
        dataset_obj = DatasetRepository(db).get_by_name(dataset)
        if not dataset_obj:
            raise HTTPException(status_code=404, detail="Dataset not found")

    items = GeographyRepository(db).list_communes(
        dataset_id=dataset_obj.id if dataset_obj else None,
        region=region,
        province=province,
    )
    return {"items": items}