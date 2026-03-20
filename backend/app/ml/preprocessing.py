import pandas as pd
from sklearn.preprocessing import StandardScaler


def build_dataframe(records: list[dict], numeric_fields: list[str]) -> pd.DataFrame:
    df = pd.DataFrame(records)

    missing = [field for field in numeric_fields if field not in df.columns]
    if missing:
        raise ValueError(f"Missing fields: {missing}")

    df = df[numeric_fields].copy()

    for col in numeric_fields:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(" ", "", regex=False)
            .str.replace(",", ".", regex=False)
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna()

    if df.empty:
        raise ValueError("No valid numeric data after preprocessing")

    return df


def scale_dataframe(df: pd.DataFrame):
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df)
    return scaled