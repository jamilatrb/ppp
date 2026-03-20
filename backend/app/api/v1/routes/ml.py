from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.ml.clustering import run_kmeans
from app.ml.prediction import run_linear_prediction
from app.ml.raw_data_clustering import run_raw_data_clustering
from app.ml.raw_data_prediction import run_raw_data_prediction
from app.ml.schemas import (
    ClusteringRequest,
    ClusteringResponse,
    PredictionRequest,
    PredictionResponse,
)

router = APIRouter(prefix="/ml", tags=["ML"])


@router.post("/clustering", response_model=ClusteringResponse)
def clustering(payload: ClusteringRequest):
    try:
        return run_kmeans(
            records=payload.records,
            numeric_fields=payload.numeric_fields,
            n_clusters=payload.n_clusters,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/prediction", response_model=PredictionResponse)
def prediction(payload: PredictionRequest):
    try:
        points = [{"x": p.x, "y": p.y} for p in payload.points]
        return run_linear_prediction(points=points, predict_x=payload.predict_x)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/raw-data/clustering")
def raw_data_clustering(
    n_clusters: int = 3,
    db: Session = Depends(get_db),
):
    try:
        return run_raw_data_clustering(db=db, n_clusters=n_clusters)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/raw-data/prediction")
def raw_data_prediction(
    region: str,
    predict_year: int,
    db: Session = Depends(get_db),
):
    try:
        return run_raw_data_prediction(
            db=db,
            region=region,
            predict_year=predict_year,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))