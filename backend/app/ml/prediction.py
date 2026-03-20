import numpy as np
from sklearn.linear_model import LinearRegression


def run_linear_prediction(points: list[dict], predict_x: float):
    if len(points) < 2:
        raise ValueError("At least 2 points are required")

    x = np.array([p["x"] for p in points], dtype=float).reshape(-1, 1)
    y = np.array([p["y"] for p in points], dtype=float)

    model = LinearRegression()
    model.fit(x, y)

    predicted_y = model.predict(np.array([[predict_x]], dtype=float))[0]

    return {
        "predict_x": float(predict_x),
        "predicted_y": float(predicted_y),
        "slope": float(model.coef_[0]),
        "intercept": float(model.intercept_),
    }