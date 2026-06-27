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

## User Guide

### What you can do

- **Register and log in**: Create a personal account and log in using JWT-based authentication. This unlocks saved commutes, analytics, and history features.
- **Predict travel duration**: Submit a route request to get an estimated travel time for the current or future trip. The backend returns a prediction based on the trained XGBoost model and live route data.
- **Get departure recommendations**: Enter your destination, desired arrival time, and travel mode to receive the best departure minute. CommuteAI factors in traffic forecasts and route conditions to suggest when you should leave.
- **Save and reuse commutes**: Store frequently used trips as named commutes so you can quickly request predictions or recommendations from the same origin/destination pair.
- **View analytics**: See a dashboard with daily time saved, on-time rate, transport mode mix, and commute trends derived from your saved and completed journeys.
- **Review history**: Browse past prediction requests and recommendation results, including confidence scores and whether you were predicted to arrive on time.

### How it works

1. **Route lookup**
   - The app uses Google Maps Distance Matrix when available to fetch current distance and duration for a route.
   - For local development or when map API access is unavailable, a physics-based mock fallback supplies route estimates.

2. **Forecasting**
   - CommuteAI generates multi-horizon travel time forecasts at +15, +30, +60, and +120 minutes.
   - These forecasts help assess how route travel time may change before your intended departure.

3. **Recommendation engine**
   - The recommendation service combines route data, forecasts, weather, holidays, and the trained ML model.
   - It returns the optimal departure timestamp, expected travel duration, confidence score, and alternate departure options.

4. **Saved commutes and personalization**
   - Saved commutes store your preferred travel mode, origin, destination, and arrival target.
   - Registered users can reuse saved commutes to get faster results and track progress over time.

5. **Analytics and history**
   - The analytics dashboard aggregates your commute performance, showing metrics like predicted on-time rate, average delay, and transportation mix.
   - History keeps a paginated log of prior predictions so you can compare outcomes and trust the model’s performance.

### Where to start

- Open the frontend at `http://localhost:3000` after running the app.
- Use the landing page to register or log in.
- Go to **Predict** to estimate travel duration for a new route.
- Go to **Recommendation** to find the best departure time.
- Save a commute from the recommendation screen to reuse it later.
- Visit **Analytics** to check your commute performance and time saved.
- Visit **History** to review previous predictions and recommendations.

---

## Tech Stack

| Layer            | Technology                                                     |
| ---------------- | -------------------------------------------------------------- |
| Frontend         | Next.js 14 (App Router), TypeScript, Tailwind CSS, Recharts    |
| Backend API      | FastAPI, Python 3.12, SQLAlchemy 2, JWT auth                   |
| Database         | PostgreSQL 16                                                  |
| ML model         | XGBoost (MAE 2.13 min, R² 0.998)                               |
| Background jobs  | APScheduler (traffic collector + nightly analytics aggregator) |
| Containerisation | Docker + Docker Compose                                        |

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

| Method | Path              | Auth     | Description                |
| ------ | ----------------- | -------- | -------------------------- |
| POST   | `/auth/register`  | —        | Create account             |
| POST   | `/auth/login`     | —        | Get JWT token              |
| GET    | `/users/me`       | ✓        | Fetch profile              |
| PATCH  | `/users/me`       | ✓        | Update profile             |
| POST   | `/predict`        | optional | Predict travel duration    |
| POST   | `/route`          | —        | Distance + duration lookup |
| POST   | `/forecast`       | optional | Multi-horizon forecast     |
| GET    | `/recommendation` | ✓        | Optimal departure time     |
| POST   | `/save-commute`   | ✓        | Save a named route         |
| GET    | `/analytics`      | ✓        | Daily rollup stats         |
| GET    | `/history`        | ✓        | Past prediction log        |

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
