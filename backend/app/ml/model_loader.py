"""
Loads the trained duration-prediction model produced by
ml-pipeline/scripts/04_train_model.py.

Path resolution is anchored to this file's location (not the process cwd)
so `uvicorn app.main:app` works the same whether you launch it from
backend/, the repo root, or inside the Docker container.
"""
import json
from functools import lru_cache
from pathlib import Path

import joblib

from app.core.config import settings

BACKEND_DIR = Path(__file__).resolve().parents[2]  # .../backend


def _resolve(path_str: str) -> Path:
    p = Path(path_str)
    if p.is_absolute():
        return p
    return (BACKEND_DIR / p).resolve()


@lru_cache
def load_model_bundle() -> dict:
    path = _resolve(settings.MODEL_PATH)
    if not path.exists():
        raise FileNotFoundError(
            f"Trained model not found at {path}. Run the ml-pipeline training "
            f"scripts (01 through 04) before starting the API, or check MODEL_PATH "
            f"in your .env."
        )
    bundle = joblib.load(path)
    return bundle  # {"model": ..., "feature_columns": [...], "model_type": "xgboost"}


@lru_cache
def load_model_metadata() -> dict:
    path = _resolve(settings.MODEL_METADATA_PATH)
    if not path.exists():
        return {"version": "unknown"}
    with open(path) as f:
        return json.load(f)


def model_version() -> str:
    meta = load_model_metadata()
    return meta.get("version", meta.get("model_type", "unknown"))
