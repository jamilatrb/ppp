import hashlib
import json
import re
import unicodedata
from typing import Any


REGION_KEYS = {
    "region", "regions", "région", "régions", "reg", "territoire",
    "nom_region", "id_region", "region_name"
}
PROVINCE_KEYS = {
    "province", "provinces", "prefecture", "préfecture",
    "nom_province", "province_name"
}
COMMUNE_KEYS = {
    "commune", "communes", "municipalite", "municipalité",
    "nom_commune", "commune_name"
}
YEAR_KEYS = {
    "annee", "année", "year", "exercice", "date", "periode", "période"
}
VALUE_KEYS = {
    "valeur", "value", "nombre", "total", "montant", "indicateur",
    "indicator_value", "val", "nb", "count", "population", "taux",
    "score", "mesure", "resultat", "résultat"
}


def strip_accents(text: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFD", text)
        if unicodedata.category(ch) != "Mn"
    )


def normalize_key(key: str) -> str:
    key = strip_accents(str(key).strip().lower())
    key = re.sub(r"[\s\-\/]+", "_", key)
    key = re.sub(r"[^a-z0-9_]", "", key)
    key = re.sub(r"_+", "_", key).strip("_")
    return key


def pick_value(row: dict[str, Any], candidates: set[str]) -> Any:
    normalized_candidates = {normalize_key(candidate) for candidate in candidates}

    for key, value in row.items():
        if normalize_key(str(key)) in normalized_candidates:
            return value

    for key, value in row.items():
        normalized = normalize_key(str(key))
        for candidate in normalized_candidates:
            if candidate in normalized or normalized in candidate:
                return value

    return None


def extract_year(value: Any) -> int | None:
    if value is None:
        return None

    if isinstance(value, int):
        return value if 1900 <= value <= 2100 else None

    text = str(value).strip()
    match = re.search(r"(19\d{2}|20\d{2}|21\d{2})", text)
    return int(match.group(1)) if match else None


def extract_numeric_value(value: Any) -> str | None:
    if value is None:
        return None

    if isinstance(value, (int, float)):
        return str(value)

    text = str(value).strip()
    if not text:
        return None

    text = text.replace("\xa0", "").replace(" ", "")
    text = text.replace(",", ".")

    match = re.search(r"-?\d+(?:\.\d+)?", text)
    return match.group(0) if match else None


def normalize_row_metadata(row: dict[str, Any]) -> dict:
    region = pick_value(row, REGION_KEYS)
    province = pick_value(row, PROVINCE_KEYS)
    commune = pick_value(row, COMMUNE_KEYS)
    year_raw = pick_value(row, YEAR_KEYS)
    indicator_value_raw = pick_value(row, VALUE_KEYS)

    return {
        "region": str(region).strip() if region not in (None, "") else None,
        "province": str(province).strip() if province not in (None, "") else None,
        "commune": str(commune).strip() if commune not in (None, "") else None,
        "year": extract_year(year_raw),
        "indicator_value": extract_numeric_value(indicator_value_raw),
    }


# -------------------------
# AJOUTS SAFE POUR INGESTION
# -------------------------

def normalize_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    text = re.sub(r"\s+", " ", text)
    return text


def normalize_name(value: Any) -> str | None:
    text = normalize_text(value)
    if not text:
        return None
    return str(text).strip()


def normalize_extras(extras: Any) -> dict[str, Any]:
    """
    Supporte:
    - list[{"key": "...", "value": "..."}]
    - dict simple
    - JSON string
    """
    if extras is None:
        return {}

    if isinstance(extras, str):
        try:
            extras = json.loads(extras)
        except Exception:
            return {}

    if isinstance(extras, dict):
        return {
            normalize_key(k): v
            for k, v in extras.items()
            if normalize_key(k)
        }

    if isinstance(extras, list):
        result: dict[str, Any] = {}
        for item in extras:
            if not isinstance(item, dict):
                continue
            key = item.get("key")
            value = item.get("value")
            norm_key = normalize_key(key) if key is not None else None
            if norm_key:
                result[norm_key] = value
        return result

    return {}


def extract_dataset_metadata_from_extras(extras: Any) -> dict[str, Any]:
    extras_dict = normalize_extras(extras)

    region = pick_value(extras_dict, REGION_KEYS)
    province = pick_value(extras_dict, PROVINCE_KEYS)
    commune = pick_value(extras_dict, COMMUNE_KEYS)
    year_raw = pick_value(extras_dict, YEAR_KEYS)

    return {
        "region": normalize_text(region),
        "province": normalize_text(province),
        "commune": normalize_text(commune),
        "year": extract_year(year_raw),
    }


def build_dataset_fingerprint(raw_dataset: dict[str, Any]) -> str:
    """
    بصمة بسيطة لمعرفة واش dataset تبدل.
    تعتمد فقط على metadata الأساسية بلا ما تربطك ببنية معقدة.
    """
    payload = {
        "ckan_id": normalize_text(raw_dataset.get("id")),
        "name": normalize_text(raw_dataset.get("name")),
        "title": normalize_text(raw_dataset.get("title")),
        "notes": normalize_text(raw_dataset.get("notes")),
        "author": normalize_text(raw_dataset.get("author")),
        "owner_org": normalize_text(raw_dataset.get("owner_org")),
        "state": normalize_text(raw_dataset.get("state")),
        "metadata_created": normalize_text(raw_dataset.get("metadata_created")),
        "metadata_modified": normalize_text(raw_dataset.get("metadata_modified")),
        "tags": raw_dataset.get("tags") or [],
        "extras": raw_dataset.get("extras") or [],
        "resources_count": len(raw_dataset.get("resources") or []),
    }

    normalized = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha1(normalized.encode("utf-8")).hexdigest()