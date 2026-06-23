# Architecture

## System Overview

CommuteAI is a full-stack traffic-prediction platform made of four independently deployable layers:

```
Browser (Next.js)
    │  HTTPS / REST
    ▼
FastAPI backend  ─── PostgreSQL 16
    │
    ├── XGBoost model (joblib artifact)
    │     └── trained by ml-pipeline/scripts/04_train_model.py
    │
    ├── Google Maps Distance Matrix (or physics-based mock if no API key)
    │
    └── APScheduler background jobs
          ├── Traffic collector (every 15 min)
          └── Analytics aggregator (nightly)
```

---

## Data Flow — a single /recommendation request

```
Client
  │  GET /api/v1/recommendation?desired_arrival_time=...&origin_lat=...
  ▼
RecommendationRouter
  │
  ├── Resolve place (google_maps_service or mock)
  │
  └── recommendation_engine.recommend_departure()
        │
        ├── Scan candidate departure times over 90-minute window (5-min steps)
        │
        ├── For each candidate → prediction_service.predict_duration()
        │     │
        │     ├── feature_builder.build_feature_row()   ◄── see Feature Parity
        │     │     ├── haversine distance × 1.32 road factor
        │     │     ├── time features (hour, dow, month, cyclical sin/cos)
        │     │     ├── holiday lookup (holiday_service)
        │     │     ├── weather lookup (weather_service / Open-Meteo)
        │     │     └── mode one-hot + route frequency encoding
        │     │
        │     └── xgboost_model.predict(X)  → duration_min
        │
        ├── Pick best candidate (minimise duration, break ties by latest departure)
        ├── Compare to naive baseline
        └── Compute confidence from tree/round spread
  │
  ├── Persist Forecast row to PostgreSQL
  └── Return RecommendationResponse JSON
```

---

## Feature Parity (critical)

The training-time feature engineering lives in:

```
ml-pipeline/scripts/03_feature_engineering.py
```

The serving-time mirror lives in:

```
backend/app/ml/feature_builder.py
```

**These two files must always produce identical feature vectors for the same input.**  If you add, rename, or drop a feature in one, do the same in the other.  The `feature_columns` list persisted to `ml-pipeline/models/feature_columns.json` is the shared contract — the model loader reads it and uses it to select/order columns at inference time.

---

## Mermaid Component Diagram

```mermaid
graph TD
    subgraph Frontend["Next.js 14 (App Router)"]
        Landing --> Login
        Login --> Dashboard
        Dashboard --> Predict
        Predict --> Analytics
        Analytics --> Settings
    end

    subgraph Backend["FastAPI (uvicorn)"]
        Auth["/auth/register+login"]
        PredictAPI["/predict"]
        RouteAPI["/route"]
        ForecastAPI["/forecast"]
        RecAPI["/recommendation"]
        SaveAPI["/save-commute"]
        AnalyticsAPI["/analytics"]
        HistoryAPI["/history"]
        UsersAPI["/users/me"]
    end

    subgraph ML["ML Pipeline"]
        Gen["01_generate_synthetic_data"]
        Clean["02_clean_data"]
        Features["03_feature_engineering"]
        Train["04_train_model"]
        Gen --> Clean --> Features --> Train
        Train --> Model["xgboost_duration_model.joblib"]
    end

    subgraph Jobs["Background Jobs (APScheduler)"]
        Collector["Traffic Collector (15 min)"]
        Aggregator["Analytics Aggregator (nightly)"]
    end

    Frontend -- REST/JSON --> Backend
    Backend -- SQLAlchemy --> PG[(PostgreSQL 16)]
    Backend -- joblib.load --> Model
    Backend -- httpx --> Maps["Google Maps API (optional)"]
    Jobs --> PG
    Collector -- httpx --> Maps
```

---

## Database Tables

| Table | Purpose |
|-------|---------|
| `users` | Account, preferences, notification flags |
| `commutes` | Saved origin/destination/mode pairs per user |
| `traffic_data` | Raw Distance Matrix samples (collector job writes here; ML pipeline trains on this) |
| `predictions` | Every `/predict` call result — used for history and accuracy tracking |
| `forecasts` | Every `/forecast` + `/recommendation` result |
| `notifications` | In-app and email notification queue |
| `analytics` | Nightly rollup of trips/savings per user — `/analytics` reads here |

---

## Model Performance (XGBoost, temporal holdout)

| Metric | Score |
|--------|-------|
| MAE | **2.13 min** |
| RMSE | 3.53 min |
| R² | 0.998 |

Holdout: last 12 days of the 105-day synthetic dataset (temporal split, not random — avoids future-leaking train/test contamination).
