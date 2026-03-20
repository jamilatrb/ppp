from pydantic import BaseModel


class RegionSummaryItem(BaseModel):
    region: str
    records_count: int
    total_value: float
    avg_value: float


class YearTrendItem(BaseModel):
    year: int
    records_count: int
    total_value: float
    avg_value: float


class RegionRankingItem(BaseModel):
    rank: int
    region: str
    score: float