from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.resource_repository import ResourceRepository
from app.schemas.resource import ResourceOut

router = APIRouter(prefix="/resources", tags=["Resources"])


@router.get("/by-dataset/{dataset_name}", response_model=list[ResourceOut])
def list_resources_by_dataset(dataset_name: str, db: Session = Depends(get_db)):
    dataset = DatasetRepository(db).get_by_name(dataset_name)
    if not dataset:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Dataset not found")
    return ResourceRepository(db).list_by_dataset_id(dataset.id)