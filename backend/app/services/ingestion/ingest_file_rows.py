import csv
import hashlib
import io
import json
from datetime import datetime
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.dataset import Dataset
from app.models.resource import Resource
from app.repositories.raw_data_repository import RawDataRepository
from app.services.transform.normalizers import normalize_row_metadata

settings = get_settings()


def build_resource_signature(dataset: Dataset, resource: Resource) -> str:
    raw = "|".join(
        [
            dataset.metadata_modified or "",
            resource.last_modified or "",
            resource.download_url or "",
            resource.url or "",
            resource.format or "",
            str(resource.size or ""),
        ]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


async def _download_text(url: str) -> str | None:
    if not url:
        return None

    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
            return response.text
    except httpx.RequestError as e:
        print(f"[INGEST] request error for {url}: {e}")
        return None
    except httpx.HTTPStatusError as e:
        print(f"[INGEST] http error for {url}: {e}")
        return None
    except Exception as e:
        print(f"[INGEST] unexpected download error for {url}: {e}")
        return None


async def _parse_resource_rows(resource: Resource) -> list[dict[str, Any]]:
    target_url = resource.download_url or resource.url
    if not target_url:
        return []

    fmt = (resource.format or "").lower().strip()
    text = await _download_text(target_url)

    if not text:
        return []

    if fmt == "csv":
        try:
            reader = csv.DictReader(io.StringIO(text))
            return [dict(row) for row in reader]
        except Exception as e:
            print(f"[INGEST] csv parse error for {target_url}: {e}")
            return []

    if fmt == "json":
        try:
            payload = json.loads(text)
        except json.JSONDecodeError as e:
            print(f"[INGEST] json parse error for {target_url}: {e}")
            return []

        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]

        if isinstance(payload, dict):
            if isinstance(payload.get("result"), list):
                return [item for item in payload["result"] if isinstance(item, dict)]
            if isinstance(payload.get("data"), list):
                return [item for item in payload["data"] if isinstance(item, dict)]

    return []


def should_reingest(dataset: Dataset, resource: Resource) -> bool:
    target_url = resource.download_url or resource.url
    if not target_url:
        return False

    fmt = (resource.format or "").lower().strip()
    if fmt not in {"csv", "json"}:
        return False

    current_signature = build_resource_signature(dataset, resource)

    if resource.ingestion_signature is None:
        return True

    return resource.ingestion_signature != current_signature


async def ingest_rows_for_resource(db: Session, dataset: Dataset, resource: Resource) -> dict:
    rows = await _parse_resource_rows(resource)
    prepared_rows = []

    for index, row in enumerate(rows, start=1):
        meta = normalize_row_metadata(row)
        prepared_rows.append(
            {
                "dataset_id": dataset.id,
                "resource_id": resource.id,
                "row_index": index,
                "row_json": json.dumps(row, ensure_ascii=False),
                "region": meta["region"],
                "province": meta["province"],
                "commune": meta["commune"],
                "year": meta["year"],
                "indicator_name": dataset.title,
                "indicator_value": meta["indicator_value"],
            }
        )

    inserted = RawDataRepository(db).replace_for_resource(resource.id, prepared_rows)
    resource.ingestion_signature = build_resource_signature(dataset, resource)
    resource.last_ingested_at = datetime.utcnow()
    db.add(resource)
    db.commit()

    return {
        "dataset": dataset.name,
        "resource": resource.name,
        "rows_inserted": inserted,
        "signature": resource.ingestion_signature,
    }