from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.services.export_service import ExportService
from app.services.indicator_service import IndicatorService

router = APIRouter(prefix="/exports", tags=["Exports"])


@router.get("/datasets.xlsx")
def export_datasets(db: Session = Depends(get_db)):
    file = ExportService(db).export_datasets_excel()

    return StreamingResponse(
        file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=datasets.xlsx"},
    )


@router.get("/summary.pdf")
def export_summary(db: Session = Depends(get_db)):
    summary = IndicatorService(db).get_summary()
    file = ExportService(db).export_summary_pdf(summary)

    return StreamingResponse(
        file,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=summary.pdf"},
    )