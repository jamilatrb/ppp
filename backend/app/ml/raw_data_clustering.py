import pandas as pd
from sqlalchemy.orm import Session

from app.models.raw_data import RawData
from app.ml.preprocessing import scale_dataframe
from sklearn.cluster import KMeans


def run_raw_data_clustering(db: Session, n_clusters: int = 3):
    rows = db.query(RawData).all()

    if not rows:
        raise ValueError("No data available")

    # transformer en dataframe
    data = []
    for r in rows:
        try:
            value = float(r.indicator_value) if r.indicator_value else None
        except ValueError:
            value = None

        data.append({
            "region": r.region,
            "year": r.year,
            "value": value,
        })

    df = pd.DataFrame(data)

    # nettoyer
    df = df.dropna()

    if df.empty:
        raise ValueError("No valid numeric data")

    # scaling
    X = df[["year", "value"]]
    X_scaled = scale_dataframe(X)

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(X_scaled)

    df["cluster"] = labels

    # résultat final
    results = df.to_dict(orient="records")

    return {
        "total": len(results),
        "n_clusters": n_clusters,
        "results": results
    }