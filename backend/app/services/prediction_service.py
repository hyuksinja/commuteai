"""
Wraps the trained model + feature builder into a single `predict_duration`
call used by the /predict, /forecast and /recommendation routes.
"""
from datetime import datetime

import numpy as np

from app.ml.feature_builder import build_feature_row
from app.ml.model_loader import load_model_bundle, model_version
from app.schemas.common import TransportModeEnum


def predict_duration(
    origin_lat: float, origin_lng: float, destination_lat: float, destination_lng: float,
    mode: TransportModeEnum, at: datetime,
) -> dict:
    bundle = load_model_bundle()
    model = bundle["model"]

    X, distance_km = build_feature_row(origin_lat, origin_lng, destination_lat, destination_lng, mode, at)
    duration_min = float(model.predict(X)[0])
    duration_min = max(duration_min, 2.0)  # floor: no trip resolves to ~0 minutes

    confidence = _confidence_score(model, X)

    return {
        "predicted_duration_min": round(duration_min, 2),
        "predicted_distance_km": round(distance_km, 2),
        "confidence_score": confidence,
        "model_version": model_version(),
    }


def _confidence_score(model, X) -> float:
    """Approximates prediction confidence from the spread of individual tree
    predictions (works for both the RandomForest baseline and XGBoost, which
    exposes per-tree predictions via `predict` on each booster round)."""
    try:
        if hasattr(model, "estimators_"):  # RandomForestRegressor
            tree_preds = np.array([t.predict(X)[0] for t in model.estimators_])
            spread = float(np.std(tree_preds))
        else:  # XGBoost — approximate via iteration_range over boosting rounds
            preds = []
            n_rounds = getattr(model, "n_estimators", 100)
            sample_rounds = range(max(1, n_rounds - 20), n_rounds, 4)
            for i in sample_rounds:
                preds.append(float(model.predict(X, iteration_range=(0, i + 1))[0]))
            spread = float(np.std(preds)) if len(preds) > 1 else 1.5
        # map spread (minutes of disagreement across trees/rounds) to a 0-1ish confidence
        confidence = max(0.55, min(0.98, 1 - spread / 12))
        return round(confidence, 3)
    except Exception:
        return 0.85  # safe default if introspection isn't supported by the model type
