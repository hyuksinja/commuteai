# CommuteAI

> **Routes tell you how. CommuteAI tells you when.**

A full-stack traffic prediction and departure-time recommendation platform for Bengaluru commuters.

---

## What it does

Every maps app tells you the fastest route right now. CommuteAI forecasts the next 90 minutes of traffic and tells you the **exact minute to walk out the door** — so you arrive on time while spending the least time on the road.

Key capabilities:

- **Departure recommendation** — given your destination and desired arrival time, get the optimal departure time, expected travel duration, confidence score, and alternatives
- **Multi-horizon forecasting** — predicted travel times at +15 / +30 / +60 / +120 minute horizons
- **Traffic route lookup** — Google Maps Distance Matrix passthrough with a physics-based mock fallback for local dev
- **Save commutes** — persist named origin/destination/mode/arrival pairs per user
- **Analytics dashboard** — daily time saved, on-time rate, transport mix from real aggregated data
- **History** — paginated log of all predictions with confidence scores

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS, Recharts |
| Backend API | FastAPI, Python 3.12, SQLAlchemy 2, JWT auth |
| Database | PostgreSQL 16 |
| ML model | XGBoost (MAE 2.13 min, R² 0.998) |
| Background jobs | APScheduler (traffic collector + nightly analytics aggregator) |
| Containerisation | Docker + Docker Compose |

---

## Repo Structure

```
commuteai/
├── backend/            FastAPI application + SQLAlchemy models
│   ├── app/
│   │   ├── api/routes/ All HTTP endpoints
│   │   ├── db/         ORM models + session
│   │   ├── ml/         Model loader + live feature builder
│   │   ├── services/   Google Maps, weather, holiday, prediction, recommendation
│   │   └── jobs/       Traffic collector + analytics aggregator
│   └── tests/          Pytest test suite
├── ml-pipeline/
│   ├── scripts/        4-step ETL + training pipeline
│   ├── data/           Generated + cleaned datasets
│   └── models/         Trained model artifact + metadata
├── frontend/           Next.js app
│   ├── app/            Pages: landing, login, dashboard, predict, analytics, settings
│   ├── components/     Shared UI + layout components
│   └── lib/            Typed API client + shared types
├── database/
│   └── schema.sql      Canonical PostgreSQL schema
├── docs/               Architecture, API spec, setup guides
└── docker-compose.yml
```

---

## Quick Start

```bash
# 1. Start the DB (Docker)
docker run -d --name cai-pg -e POSTGRES_DB=commuteai -e POSTGRES_USER=commuteai \
  -e POSTGRES_PASSWORD=commuteai_dev_pw -p 5432:5432 postgres:16-alpine

# 2. Apply schema
psql -h localhost -U commuteai -d commuteai -f database/schema.sql

# 3. Train the model
cd ml-pipeline
for i in 01 02 03 04; do python scripts/${i}_*.py; done
cd ..

# 4. Start the backend
cd backend && cp .env.example .env && pip install -r requirements.txt
uvicorn app.main:app --reload &

# 5. Start the frontend
cd frontend && cp .env.example .env.local && npm install && npm run dev
```

Full instructions: **[docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md)**

---

## API Endpoints

All endpoints are prefixed with `/api/v1`.

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | — | Create account |
| POST | `/auth/login` | — | Get JWT token |
| GET | `/users/me` | ✓ | Fetch profile |
| PATCH | `/users/me` | ✓ | Update profile |
| POST | `/predict` | optional | Predict travel duration |
| POST | `/route` | — | Distance + duration lookup |
| POST | `/forecast` | optional | Multi-horizon forecast |
| GET | `/recommendation` | ✓ | Optimal departure time |
| POST | `/save-commute` | ✓ | Save a named route |
| GET | `/analytics` | ✓ | Daily rollup stats |
| GET | `/history` | ✓ | Past prediction log |

Interactive docs (auto-generated from code): **http://localhost:8000/docs**

---

## Interactive Demo

An interactive single-file React demo (no backend required) is available as `CommuteAI.jsx` alongside this project. It runs entirely in the browser using a simulated prediction engine and is useful for previewing the UI before spinning up the full stack.

---

## Documentation

- [Architecture overview](docs/ARCHITECTURE.md)
- [Local setup](docs/LOCAL_SETUP.md)

---

## License

MIT
