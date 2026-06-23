"""
03_feature_engineering.py
==========================
Builds the model-ready feature matrix from cleaned traffic data.

Feature parity note (important):
  `backend/app/ml/feature_builder.py` re-implements this exact transformation
  for a single live request at serving time. If you change a feature here,
  mirror the change there — see docs/ARCHITECTURE.md "Feature parity" note.

Features:
  hour, minute_bucket, day_of_week, is_weekend, month, is_holiday,
  is_special_event, weather_code, temperature_celsius, distance_km,
  mode_<onehot>, route_id (frequency-encoded origin/destination pair)

Target:
  duration_in_traffic_min

Output: ml-pipeline/data/features.csv + ml-pipeline/models/feature_columns.json
"""
import json
import pandas as pd
import numpy as np

IN_PATH = "/home/claude/commuteai/ml-pipeline/data/cleaned_traffic_data.csv"
OUT_PATH = "/home/claude/commuteai/ml-pipeline/data/features.csv"
FEATURE_COLUMNS_PATH = "/home/claude/commuteai/ml-pipeline/models/feature_columns.json"

MODE_LIST = ["car", "bike", "metro", "bus", "walk", "mixed"]
WEATHER_CODE = {"clear": 0, "rain": 1, "overcast": 2}


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    df["collected_at"] = pd.to_datetime(df["collected_at"])

    df["hour"] = df["collected_at"].dt.hour
    df["minute_bucket"] = (df["collected_at"].dt.minute // 15)  # 0..3
    df["day_of_week"] = df["collected_at"].dt.dayofweek          # 0=Mon..6=Sun
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["month"] = df["collected_at"].dt.month
    df["is_holiday"] = df["is_holiday"].astype(int)
    df["is_special_event"] = df["is_special_event"].astype(int)
    df["weather_code"] = df["weather_condition"].map(WEATHER_CODE).fillna(0).astype(int)
    df["distance_km"] = df["distance_meters"] / 1000.0

    # cyclical encodings so the model understands hour 23 is close to hour 0
    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
    df["dow_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
    df["dow_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

    # one-hot the transport mode (small, fixed cardinality -> safe to one-hot)
    for m in MODE_LIST:
        df[f"mode_{m}"] = (df["transport_mode"] == m).astype(int)

    # frequency-encode the route (origin/destination pair) — keeps the feature
    # space small & bounded even as new routes are added in production
    route_freq = df["commute_label"].value_counts(normalize=True)
    df["route_freq"] = df["commute_label"].map(route_freq)

    df["duration_in_traffic_min"] = df["duration_in_traffic_seconds"] / 60.0

    feature_cols = [
        "hour", "minute_bucket", "day_of_week", "is_weekend", "month",
        "is_holiday", "is_special_event", "weather_code", "temperature_celsius",
        "distance_km", "hour_sin", "hour_cos", "dow_sin", "dow_cos", "route_freq",
    ] + [f"mode_{m}" for m in MODE_LIST]

    route_freq_map = df.drop_duplicates("commute_label").set_index("commute_label")["route_freq"].to_dict()
    default_route_freq = float(df["route_freq"].mean())

    with open(FEATURE_COLUMNS_PATH, "w") as f:
        json.dump({
            "feature_columns": feature_cols,
            "mode_list": MODE_LIST,
            "weather_code": WEATHER_CODE,
            "route_freq_map": route_freq_map,
            "default_route_freq": default_route_freq,
        }, f, indent=2)

    return df[feature_cols + ["duration_in_traffic_min", "commute_label", "transport_mode", "collected_at"]]


if __name__ == "__main__":
    df = pd.read_csv(IN_PATH)
    feat = engineer(df)
    feat.to_csv(OUT_PATH, index=False)
    print(f"Engineered {len(feat):,} rows x {feat.shape[1]} columns -> {OUT_PATH}")
    print(f"Feature columns saved -> {FEATURE_COLUMNS_PATH}")
