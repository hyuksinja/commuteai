# Folder Structure

```
commuteai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py              # get_current_user, get_current_user_optional
│   │   │   └── routes/              # one file per resource: auth, users, predict,
│   │   │                            #   route, forecast, recommendation, commute,
│   │   │                            #   analytics, history
│   │   ├── core/
│   │   │   ├── config.py            # Settings (env-driven)
│   │   │   └── security.py          # password hashing, JWT encode/decode
│   │   ├── db/
│   │   │   ├── database.py          # engine, SessionLocal, get_db
│   │   │   └── models.py            # SQLAlchemy ORM models (mirrors schema.sql)
│   │   ├── ml/
│   │   │   ├── model_loader.py      # loads the joblib model artifact
│   │   │   └── feature_builder.py   # live feature engineering (mirrors ml-pipeline)
│   │   ├── services/
│   │   │   ├── google_maps_service.py
│   │   │   ├── prediction_service.py
│   │   │   ├── recommendation_engine.py
│   │   │   ├── weather_service.py
│   │   │   └── holiday_service.py
│   │   ├── jobs/
│   │   │   ├── traffic_collector.py     # APScheduler: every 15 min
│   │   │   └── analytics_aggregator.py  # APScheduler: nightly
│   │   ├── schemas/                 # Pydantic request/response models
│   │   └── main.py                  # FastAPI app, CORS, router registration
│   ├── tests/                       # pytest suite (own isolated DB)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── ml-pipeline/
│   ├── scripts/
│   │   ├── 01_generate_synthetic_data.py
│   │   ├── 02_clean_data.py
│   │   ├── 03_feature_engineering.py
│   │   └── 04_train_model.py
│   ├── data/                        # generated CSVs (gitignored in practice)
│   └── models/                      # xgboost_duration_model.joblib + metadata
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx                 # landing page
│   │   ├── login/page.tsx
│   │   ├── dashboard/{layout,page}.tsx
│   │   ├── predict/{layout,page}.tsx
│   │   ├── analytics/{layout,page}.tsx
│   │   └── settings/{layout,page}.tsx
│   ├── components/
│   │   ├── layout/                  # AuthProvider, Sidebar, MobileTabBar, TopBar, Logo
│   │   └── ui/                      # Card, Badge, FlapDisplay, ModePicker, Toggle
│   ├── lib/
│   │   ├── api.ts                   # typed fetch client
│   │   ├── types.ts                 # shared TS types (mirror Pydantic schemas)
│   │   └── areas.ts                 # Bengaluru locality + mode constants
│   ├── package.json
│   ├── tailwind.config.ts
│   └── Dockerfile
│
├── database/
│   └── schema.sql                   # canonical PostgreSQL schema
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_SPEC.md
│   ├── LOCAL_SETUP.md
│   └── FOLDER_STRUCTURE.md          # (this file)
│
├── docker-compose.yml
└── README.md
```
