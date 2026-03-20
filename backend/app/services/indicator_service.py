from collections import Counter

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.redis_client import redis_cache
from app.repositories.dataset_repository import DatasetRepository

settings = get_settings()


class IndicatorService:
    def __init__(self, db: Session):
        self.repo = DatasetRepository(db)

    # -----------------------------
    # Utils
    # -----------------------------
    def _clean_str(self, value: str | None) -> str | None:
        if not value:
            return None
        cleaned = value.strip().lower()
        return cleaned or None

    def _normalize_format(self, fmt: str | None) -> str | None:
        if not fmt:
            return None
        cleaned = fmt.strip().upper()
        return cleaned or None

    def _clean_list(self, values) -> list[str]:
        if not values:
            return []

        cleaned = {
            item
            for item in (self._clean_str(v) for v in values)
            if item
        }
        return list(cleaned)

    # -----------------------------
    # Cache keys
    # -----------------------------
    def _filters_cache_key(self) -> str:
        return "indicators:filters"

    def _summary_cache_key(self) -> str:
        return "indicators:summary"

    def _by_theme_cache_key(self) -> str:
        return "indicators:by-theme"

    def invalidate_cache(self) -> None:
        redis_cache.delete_pattern("indicators:*")

    # -----------------------------
    # Filters
    # -----------------------------
    def get_filters(self):
        cache_key = self._filters_cache_key()
        cached = redis_cache.get_json(cache_key)
        if cached is not None:
            return cached

        datasets, _ = self.repo.list(page=1, limit=2000)

        themes = set()
        formats = set()
        organizations = set()
        tags = set()

        for d in datasets:
            theme = self._clean_str(getattr(d, "theme", None))
            org = self._clean_str(getattr(d, "organization", None))

            if theme:
                themes.add(theme)

            if org:
                organizations.add(org)

            raw_tags = getattr(d, "tags", [])
            for t in self._clean_list(raw_tags):
                tags.add(t)

            resources = getattr(d, "resources", [])
            for r in resources:
                fmt = self._normalize_format(getattr(r, "format", None))
                if fmt:
                    formats.add(fmt)

        result = {
            "themes": sorted(themes),
            "formats": sorted(formats),
            "organizations": sorted(organizations),
            "tags": sorted(tags),
        }

        redis_cache.set_json(cache_key, result)
        return result

    # -----------------------------
    # Summary
    # -----------------------------
    def get_summary(self):
        cache_key = self._summary_cache_key()
        cached = redis_cache.get_json(cache_key)
        if cached is not None:
            return cached

        datasets, total = self.repo.list(page=1, limit=2000)

        formats_counter = Counter()
        total_resources = 0
        themes = set()

        for d in datasets:
            theme = self._clean_str(getattr(d, "theme", None))
            if theme:
                themes.add(theme)

            resources = getattr(d, "resources", [])
            total_resources += len(resources)

            for r in resources:
                fmt = self._normalize_format(getattr(r, "format", None))
                if fmt:
                    formats_counter[fmt] += 1

        result = {
            "total_themes": len(themes),
            "total_datasets": total,
            "total_resources": total_resources,
            "formats_count": dict(formats_counter),
        }

        redis_cache.set_json(cache_key, result)
        return result

    # -----------------------------
    # Datasets by theme
    # -----------------------------
    def get_datasets_by_theme(self):
        cache_key = self._by_theme_cache_key()
        cached = redis_cache.get_json(cache_key)
        if cached is not None:
            return cached

        datasets, _ = self.repo.list(page=1, limit=2000)

        counter = Counter()

        for d in datasets:
            theme = self._clean_str(getattr(d, "theme", None))
            if theme:
                counter[theme] += 1

        result = [
            {"theme": theme, "datasets_count": count}
            for theme, count in sorted(counter.items())
        ]

        redis_cache.set_json(cache_key, result)
        return result
        # -----------------------------
    # Search
    # -----------------------------
    def search_datasets(self, query: str, limit: int = 20):
        query_clean = self._clean_str(query)
        if not query_clean:
            return {
                "query": query,
                "total": 0,
                "items": [],
            }

        datasets, _ = self.repo.list(page=1, limit=2000)

        results = []

        for d in datasets:
            name = getattr(d, "name", "") or ""
            theme = getattr(d, "theme", None)
            organization = getattr(d, "organization", None)
            tags = getattr(d, "tags", []) or []
            resources = getattr(d, "resources", []) or []

            haystack_parts = [
                self._clean_str(name) or "",
                self._clean_str(theme) or "",
                self._clean_str(organization) or "",
                " ".join(self._clean_list(tags)),
            ]
            haystack = " ".join(haystack_parts)

            if query_clean in haystack:
                results.append({
                    "name": name,
                    "theme": theme,
                    "organization": organization,
                    "tags": tags,
                    "resources_count": len(resources),
                })

        results = results[:limit]

        return {
            "query": query,
            "total": len(results),
            "items": results,
        }