from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.dataset import Dataset
from app.models.theme import Theme
from app.services.ingestion.ingest_datasets import sync_datasets_for_theme
from app.services.ingestion.ingest_file_rows import ingest_rows_for_resource, should_reingest
from app.services.ingestion.ingest_themes import sync_themes
from app.services.indicator_service import IndicatorService

async def sync_all_data(db: Session) -> dict:
    theme_result = await sync_themes(db)
    themes = db.execute(select(Theme)).scalars().all()

    dataset_total = 0
    resource_total = 0
    ingested_resources = 0
    raw_rows_total = 0
    ingestion_details = []

    for theme in themes:
        result = await sync_datasets_for_theme(db, theme)
        dataset_total += result["synced_datasets"]
        resource_total += result["synced_resources"]

    datasets = db.execute(
        select(Dataset).options(selectinload(Dataset.resources))
    ).scalars().unique().all()

    for dataset in datasets:
        for resource in dataset.resources:
            if should_reingest(dataset, resource):
                result = await ingest_rows_for_resource(db, dataset, resource)
                ingested_resources += 1
                raw_rows_total += result["rows_inserted"]
                ingestion_details.append(result)
    IndicatorService(db).invalidate_cache()
    return {
        "themes": theme_result["synced_themes"],
        "datasets": dataset_total,
        "resources": resource_total,
        "ingested_resources": ingested_resources,
        "raw_rows": raw_rows_total,
        "ingestion_details": ingestion_details,
    }