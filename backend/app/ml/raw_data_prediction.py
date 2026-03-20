import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from sklearn.linear_model import LinearRegression

from app.models.raw_data import RawData


def run_raw_data_prediction(
    db: Session,
    region: str,
    predict_year: int,
):
    rows = (
        db.query(RawData)
        .filter(RawData.region == region)
        .order_by(RawData.year)
        .all()
    )

    if not rows:
        raise ValueError("No data for this region")

    data = []
    for r in rows:
        try:
            value = float(r.indicator_value) if r.indicator_value else None
        except ValueError:
            value = None

        data.append({
            "year": r.year,
            "value": value,
        })

    df = pd.DataFrame(data).dropna()

    if len(df) < 2:
        raise ValueError("Not enough data for prediction")

    X = df["year"].values.reshape(-1, 1)
    y = df["value"].values

    model = LinearRegression()
    model.fit(X, y)

    predicted_value = model.predict(np.array([[predict_year]]))[0]

    return {
        "region": region,
        "predict_year": predict_year,
        "predicted_value": float(predicted_value),
        "slope": float(model.coef_[0]),
        "intercept": float(model.intercept_),
        "history": df.to_dict(orient="records"),
    }