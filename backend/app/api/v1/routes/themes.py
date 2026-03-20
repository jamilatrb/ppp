from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.theme_repository import ThemeRepository
from app.schemas.theme import ThemeOut
from fastapi import HTTPException
from app.services.capability_service import CapabilityService
from app.services.insight_service import InsightService

router = APIRouter(prefix="/themes", tags=["Themes"])
@router.get("", response_model=list[ThemeOut])
def list_themes(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = None,
    db: Session = Depends(get_db),
):
    items, _ = ThemeRepository(db).list(page=page, limit=limit, search=search)
    return items


@router.get("/{theme_name}", response_model=ThemeOut)
def get_theme(theme_name: str, db: Session = Depends(get_db)):
    theme = ThemeRepository(db).get_by_name(theme_name)
    if not theme:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Theme not found")
    return theme


@router.get("/{theme_name}/capabilities")
def theme_capabilities(
    theme_name: str,
    db: Session = Depends(get_db),
):
    result = CapabilityService(db).get_theme_capabilities(theme_name)

    if not result:
        raise HTTPException(status_code=404, detail="Theme not found")

    return result




@router.get("/{theme_name}/insights")
def theme_insights(
    theme_name: str,
    db: Session = Depends(get_db),
):
    result = InsightService(db).get_theme_insights(theme_name)

    if not result:
        raise HTTPException(status_code=404, detail="Theme not found")

    return result