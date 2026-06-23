"""
Builds the exact feature vector the trained model expects, for a single
live request. This MUST stay in lockstep with
ml-pipeline/scripts/03_feature_engineering.py — see the "feature parity"
note in that file's docstring and in docs/ARCHITECTURE.md.
"""
import math
from datetime import datetime
from functools import lru_cache
from pathlib import Path
import json

import pandas as pd

from app.schemas.common import TransportModeEnum
from app.services.holiday_service import is_holiday
from app.services.weather_service import get_weather
from app.utils.geo import haversine_km
from app.ml.model_loader import BACKEND_DIR, _resolve
from app.core.config import settings

MODE_LIST = ["car", "bike", "metro", "bus", "walk", "mixed"]


@lru_cache
def _feature_meta() -> dict:
    path = _resolve(settings.MODEL_METADATA_PATH).parent / "feature_columns.json"
    with open(path) as f:
        return json.load(f)


def build_feature_row(
    origin_lat: float, origin_lng: float, destination_lat: float, destination_lng: float,
    mode: TransportModeEnum, at: datetime,
) -> pd.DataFrame:
    meta = _feature_meta()
    feature_cols = meta["feature_columns"]

    distance_km = haversine_km(origin_lat, origin_lng, destination_lat, destination_lng) * 1.32

    weather = get_weather(origin_lat, origin_lng, at)

    route_freq_map = meta.get("route_freq_map", {})
    default_route_freq = meta.get("default_route_freq", 1.0 / max(len(route_freq_map), 1))
    # Live requests rarely match a training-set route label exactly (those
    # were synthetic "locality__locality" keys). We don't have a robust
    # nearest-neighbour locality index wired up yet, so unseen routes use
    # the dataset-wide average — documented above and in ARCHITECTURE.md.
    route_freq = default_route_freq

    row = {
        "hour": at.hour,
        "minute_bucket": at.minute // 15,
        "day_of_week": at.weekday(),
        "is_weekend": int(at.weekday() >= 5),
        "month": at.month,
        "is_holiday": int(is_holiday(at.date())),
        "is_special_event": 0,
        "weather_code": weather["weather_code"],
        "temperature_celsius": weather["temperature_celsius"],
        "distance_km": distance_km,
        "hour_sin": math.sin(2 * math.pi * at.hour / 24),
        "hour_cos": math.cos(2 * math.pi * at.hour / 24),
        "dow_sin": math.sin(2 * math.pi * at.weekday() / 7),
        "dow_cos": math.cos(2 * math.pi * at.weekday() / 7),
        "route_freq": route_freq,
    }
    for m in MODE_LIST:
        row[f"mode_{m}"] = 1 if mode.value == m else 0

    return pd.DataFrame([row])[feature_cols], distance_km
