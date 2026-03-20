from typing import Any

from pydantic import BaseModel, Field


class ClusteringRequest(BaseModel):
    records: list[dict[str, Any]]
    numeric_fields: list[str]
    n_clusters: int = Field(3, ge=2, le=10)


class ClusteredRecord(BaseModel):
    data: dict[str, Any]
    cluster: int


class ClusteringResponse(BaseModel):
    total: int
    n_clusters: int
    results: list[ClusteredRecord]


class PredictionPoint(BaseModel):
    x: float
    y: float


class PredictionRequest(BaseModel):
    points: list[PredictionPoint]
    predict_x: float


class PredictionResponse(BaseModel):
    predict_x: float
    predicted_y: float
    slope: float
    intercept: float