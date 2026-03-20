from sklearn.cluster import KMeans

from app.ml.preprocessing import build_dataframe, scale_dataframe


def run_kmeans(records: list[dict], numeric_fields: list[str], n_clusters: int):
    df = build_dataframe(records, numeric_fields)
    scaled = scale_dataframe(df)

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(scaled)

    clean_records = []
    valid_indexes = df.index.tolist()

    for idx, label in zip(valid_indexes, labels):
        clean_records.append(
            {
                "data": records[idx],
                "cluster": int(label),
            }
        )

    return {
        "total": len(clean_records),
        "n_clusters": n_clusters,
        "results": clean_records,
    }