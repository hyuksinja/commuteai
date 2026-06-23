# Local Development Setup

## Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (or Docker)
- Git

---

## 1. Clone and navigate

```bash
git clone <repo-url> commuteai
cd commuteai
```

---

## 2. Database

**Option A — Docker one-liner:**
```bash
docker run -d --name commuteai-pg \
  -e POSTGRES_DB=commuteai \
  -e POSTGRES_USER=commuteai \
  -e POSTGRES_PASSWORD=commuteai_dev_pw \
  -p 5432:5432 postgres:16-alpine
```

**Option B — local Postgres:**
```bash
psql -U postgres -c "CREATE USER commuteai WITH PASSWORD 'commuteai_dev_pw' CREATEDB;"
psql -U postgres -c "CREATE DATABASE commuteai OWNER commuteai;"
```

Apply schema:
```bash
psql -h localhost -U commuteai -d commuteai -f database/schema.sql
```

---

## 3. ML pipeline (train the model)

```bash
cd ml-pipeline
python scripts/01_generate_synthetic_data.py
python scripts/02_clean_data.py
python scripts/03_feature_engineering.py
python scripts/04_train_model.py
cd ..
```

This produces `ml-pipeline/models/xgboost_duration_model.joblib` — the artifact the backend serves.

---

## 4. Backend

```bash
cd backend
cp .env.example .env          # edit SECRET_KEY, GOOGLE_MAPS_API_KEY if desired
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API is now live at **http://localhost:8000**. Interactive docs at **/docs**.

---

## 5. Frontend

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

App is now at **http://localhost:3000**.

---

## 6. Running tests

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

Tests run against an isolated `commuteai_test` database (created automatically).

---

## 7. Docker Compose (all-in-one)

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

> The ML model must be trained (step 3) before building the backend Docker image, as it is bind-mounted from `./ml-pipeline/models/`.
