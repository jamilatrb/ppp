from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.services.ingestion.sync_all import sync_all_data

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/sync")
async def manual_sync(db: Session = Depends(get_db)):
    return await sync_all_data(db)