from pydantic import BaseModel
from typing import List, Dict


class FiltersOut(BaseModel):
    themes: List[str]
    formats: List[str]
    organizations: List[str]
    tags: List[str]


class SummaryOut(BaseModel):
    total_themes: int
    total_datasets: int
    total_resources: int
    formats_count: Dict[str, int]


class ThemeCount(BaseModel):
    theme: str
    datasets_count: int


class SearchResultItem(BaseModel):
    name: str
    theme: str | None = None
    organization: str | None = None
    tags: List[str] = []
    resources_count: int


class SearchResultsOut(BaseModel):
    query: str
    total: int
    items: List[SearchResultItem]