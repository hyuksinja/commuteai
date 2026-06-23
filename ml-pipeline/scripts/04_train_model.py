"""
04_train_model.py
==================
Trains the travel-duration regressor served by the FastAPI /predict,
/forecast and /recommendation endpoints.

Evaluation strategy: a TEMPORAL holdout (last 12 days of collected data),
not a random split — random splits leak future traffic patterns into the
training set and overstate accuracy for a time-series-like problem.

Trains both a baseline (RandomForest) and the production model (XGBoost),
prints comparable metrics for both, and saves the better one.

Outputs:
  ml-pipeline/models/xgboost_duration_model.joblib
  ml-pipeline/models/model_metadata.json
"""
import json
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb

FEATURES_PATH = "/home/claude/commuteai/ml-pipeline/data/features.csv"
FEATURE_COLUMNS_PATH = "/home/claude/commuteai/ml-pipeline/models/feature_columns.json"
MODEL_OUT = "/home/claude/commuteai/ml-pipeline/models/xgboost_duration_model.joblib"
METADATA_OUT = "/home/claude/commuteai/ml-pipeline/models/model_metadata.json"


def temporal_split(df: pd.DataFrame, holdout_days: int = 12):
    df = df.sort_values("collected_at")
    cutoff = df["collected_at"].max() - pd.Timedelta(days=holdout_days)
    train = df[df["collected_at"] <= cutoff]
    test = df[df["collected_at"] > cutoff]
    return train, test


def evaluate(name, model, X_test, y_test):
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2 = r2_score(y_test, preds)
    print(f"  {name:<14} MAE={mae:6.2f} min   RMSE={rmse:6.2f} min   R2={r2:.3f}")
    return {"mae_min": round(mae, 3), "rmse_min": round(rmse, 3), "r2": round(r2, 4)}


def main():
    with open(FEATURE_COLUMNS_PATH) as f:
        meta = json.load(f)
    feature_cols = meta["feature_columns"]

    df = pd.read_csv(FEATURES_PATH, parse_dates=["collected_at"])
    train_df, test_df = temporal_split(df, holdout_days=12)
    print(f"Train rows: {len(train_df):,}   Test rows (last 12 days): {len(test_df):,}")

    X_train, y_train = train_df[feature_cols], train_df["duration_in_traffic_min"]
    X_test, y_test = test_df[feature_cols], test_df["duration_in_traffic_min"]

    print("\nTraining baseline: RandomForestRegressor")
    rf = RandomForestRegressor(n_estimators=150, max_depth=12, n_jobs=-1, random_state=42)
    t0 = time.time()
    rf.fit(X_train, y_train)
    rf_time = time.time() - t0
    rf_metrics = evaluate("RandomForest", rf, X_test, y_test)

    print("\nTraining production model: XGBoost")
    xgb_model = xgb.XGBRegressor(
        n_estimators=400,
        max_depth=7,
        learning_rate=0.05,
        subsample=0.85,
        colsample_bytree=0.85,
        reg_lambda=1.0,
        random_state=42,
        n_jobs=-1,
        objective="reg:squarederror",
    )
    t0 = time.time()
    xgb_model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
    xgb_time = time.time() - t0
    xgb_metrics = evaluate("XGBoost", xgb_model, X_test, y_test)

    # Pick the better model on MAE
    best_name, best_model, best_metrics, best_time = (
        ("xgboost", xgb_model, xgb_metrics, xgb_time)
        if xgb_metrics["mae_min"] <= rf_metrics["mae_min"]
        else ("random_forest", rf, rf_metrics, rf_time)
    )
    print(f"\nSelected production model: {best_name} (lower MAE wins)")

    importances = None
    if best_name == "xgboost":
        importances = dict(zip(feature_cols, [round(float(v), 4) for v in best_model.feature_importances_]))
        importances = dict(sorted(importances.items(), key=lambda kv: -kv[1])[:8])
        print("Top feature importances:", importances)

    joblib.dump({"model": best_model, "feature_columns": feature_cols, "model_type": best_name}, MODEL_OUT)

    metadata = {
        "model_type": best_name,
        "trained_at": pd.Timestamp.now(tz="UTC").isoformat(),
        "n_train_rows": int(len(train_df)),
        "n_test_rows": int(len(test_df)),
        "holdout_strategy": "temporal_last_12_days",
        "metrics": {"random_forest": rf_metrics, "xgboost": xgb_metrics, "selected": best_metrics},
        "train_seconds": {"random_forest": round(rf_time, 2), "xgboost": round(xgb_time, 2)},
        "top_feature_importances": importances,
        "feature_columns": feature_cols,
        "version": "v1.0.0",
    }
    with open(METADATA_OUT, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nSaved model -> {MODEL_OUT}")
    print(f"Saved metadata -> {METADATA_OUT}")


if __name__ == "__main__":
    main()
