# CommuteAI Project Documentation Report

---

## Executive Summary

**CommuteAI** is a full‑stack traffic‑prediction and departure‑time recommendation platform built for Bengaluru commuters. It forecasts traffic conditions for the next 90 minutes and provides the exact minute you should leave to arrive on time while minimizing travel time. The system combines real‑time route lookup (Google Maps Distance Matrix), a physics‑based fallback, a trained XGBoost model, and auxiliary data (weather, holidays) to generate multi‑horizon forecasts and optimal departure recommendations.

---

## Does the Project Use Retrieval‑Augmented Generation (RAG)?

Yes. The repository contains a **`backend/app/rag`** package that implements a classic RAG pipeline:
* **`client.py`** – Wrapper around an embedding model used to convert text chunks into vector embeddings.
* **`ingest.py`** – Walks through documentation files, splits them into overlapping chunks, embeds each chunk, and stores the embeddings in the PostgreSQL database (`DocumentEmbedding` table).
* **`llm.py`** – (not shown in detail) would expose an LLM interface for generating answers using the retrieved documents.
* **`prompt.py` & `schemas.py`** – Define request/response schemas and prompt templates.
* **`db.py`** – Handles database interactions for storing and querying document embeddings.

Thus the platform can retrieve relevant textual knowledge (e.g., API docs, architecture notes) to augment language‑model responses, which is useful for the **assistant** API endpoint (`backend/app/api/routes/assistant.py`).

---

## High‑Level Architecture

| Layer | Technology | Responsibilities |
|-------|------------|-------------------|
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind CSS, Recharts | UI for registration, prediction, recommendation, analytics, and history. |
| **Backend API** | FastAPI, Python 3.12, SQLAlchemy 2, JWT auth | Exposes REST endpoints, orchestrates route lookup, forecasting, recommendation, and RAG services. |
| **Database** | PostgreSQL 16 | Stores user accounts, saved commutes, prediction logs, analytics roll‑ups, and document embeddings for RAG. |
| **ML Model** | XGBoost (trained on synthetic + historic traffic data) | Provides multi‑horizon travel‑time forecasts. |
| **Background Jobs** | APScheduler | Periodic traffic data collection and nightly analytics aggregation. |
| **RAG Subsystem** | Custom Python modules (`backend/app/rag/*`) | Ingests markdown/text documentation, creates vector embeddings, and enables LLM‑augmented queries. |
| **Containerisation** | Docker & Docker‑Compose | Encapsulates all services for easy local development and deployment. |

---

## Detailed Workflow

1. **User Interaction** – The user registers/logs in (JWT). They can:
   * Request a travel‑time prediction for a specific route.
   * Ask for a departure recommendation given a desired arrival time.
   * Save a commute for reuse.
   * View analytics and history.
2. **Route Lookup** – `backend/app/services/route.py` calls the Google Maps Distance Matrix API (or a physics‑based mock) to obtain current distance and duration.
3. **Feature Building** – `backend/app/ml/feature_builder.py` combines route data with contextual features (weather, holidays) and passes them to the XGBoost model.
4. **Forecasting** – The model returns travel‑time forecasts for horizons +15 min, +30 min, +60 min, +120 min.
5. **Recommendation Engine** – `backend/app/services/recommendation.py` evaluates the forecasts against the target arrival time, selects the optimal departure timestamp, and produces alternative options with confidence scores.
6. **Persistence** – Saved commutes, prediction logs, and analytics are stored in PostgreSQL via SQLAlchemy models.
7. **Analytics** – A nightly APScheduler job aggregates daily time‑saved metrics, on‑time rates, and transport‑mode mix for the dashboard.
8. **RAG Query (Assistant Endpoint)** – When a request hits `/api/v1/assistant`, the backend:
   * Retrieves relevant chunks from `DocumentEmbedding` using similarity search.
   * Passes retrieved context plus the user query to an LLM (configured in `rag/llm.py`).
   * Returns a synthesized answer enriched with documentation snippets.
9. **Frontend Rendering** – The Next.js app consumes the JSON responses, updates UI components, and shows charts (Recharts) for analytics.

---

## Repository Structure & Significance

```
commuteai/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/        # HTTP endpoint definitions (auth, predict, recommend, assistant, etc.)
│   │   ├── db/                # SQLAlchemy models and session handling
│   │   ├── ml/                # Model loader, feature builder, and inference utilities
│   │   ├── rag/               # Retrieval‑Augmented Generation modules
│   │   │   ├── client.py      # Embedding client (e.g., OpenAI/​sentence‑transformers)
│   │   │   ├── db.py          # DB helpers for embeddings
│   │   │   ├── ingest.py      # Document chunking & embedding ingestion pipeline
│   │   │   ├── llm.py         # LLM wrapper used by the assistant endpoint
│   │   │   ├── prompt.py      # Prompt templates for the assistant
│   │   │   └── schemas.py     # Pydantic schemas for RAG requests/responses
│   │   ├── jobs/              # APScheduler background jobs (traffic collector, analytics)
│   │   └── services/          # Core business‑logic services (route, forecast, recommendation)
│   └── tests/                # Pytest suite for backend
├── ml-pipeline/            # Data‑engineering & model‑training scripts
│   ├── scripts/               # 01‑04: synthetic data generation, cleaning, training, export
│   ├── data/                  # Generated/cleaned datasets
│   └── models/                # Trained XGBoost model artifact + metadata
├── frontend/                # Next.js front‑end
│   ├── app/                  # App Router pages (landing, login, dashboard, predict…)
│   ├── components/           # Shared UI components and layout
│   └── lib/                  # Typed API client, shared types, utilities
├── database/                # PostgreSQL schema (`schema.sql`)
├── docs/                    # Architecture diagrams, API spec, setup guides
├── docker-compose.yml       # Multi‑container orchestration (postgres, backend, frontend)
├── .gitignore
├── README.md                # Project overview (this file) 
└── ...
```

* **`backend/app/rag`** – Implements the RAG pipeline; essential for the **assistant** API that can answer documentation‑style queries.
* **`ml-pipeline`** – Holds the reproducible training workflow; enables re‑training the XGBoost model with fresh traffic data.
* **`frontend`** – Provides a polished UI with dark‑mode ready Tailwind styling and Recharts visualisations.
* **`database/schema.sql`** – Source of truth for table definitions, used both locally and in production migrations.
* **`docker-compose.yml`** – One‑command setup for developers: launches PostgreSQL, the FastAPI server, and the Next.js dev server.

---

## Running the Project Locally (Quick Recap)

```bash
# 1. Start PostgreSQL
docker run -d --name cai-pg -e POSTGRES_DB=commuteai \
  -e POSTGRES_USER=commuteai -e POSTGRES_PASSWORD=commuteai_dev_pw \
  -p 5432:5432 postgres:16-alpine

# 2. Apply the schema
psql -h localhost -U commuteai -d commuteai -f database/schema.sql

# 3. Train / load the model (if needed)
cd ml-pipeline && for i in 01 02 03 04; do python scripts/${i}_*.py; done && cd ..

# 4. Start the backend
cd backend && cp .env.example .env && pip install -r requirements.txt && uvicorn app.main:app --reload

# 5. Start the frontend
cd ../frontend && cp .env.example .env.local && npm install && npm run dev
```

Visit `http://localhost:3000` for the UI and `http://localhost:8000/docs` for the interactive FastAPI docs.

---

## Key Design Decisions

* **RAG Integration** – Storing document embeddings in the same PostgreSQL DB simplifies deployment and enables joint vector‑text queries without a separate vector store.
* **Chunk Overlap** – Overlapping text chunks (size 500 chars, overlap 50) improves recall for multi‑sentence queries.
* **Physics‑Based Mock** – Allows developers to work without Google Maps API keys while preserving realistic route behavior.
* **XGBoost Model** – Chosen for its speed and deterministic inference, crucial for low‑latency recommendation responses.
* **APScheduler Jobs** – Decouple heavy traffic collection and analytics aggregation from the request‑response path.

---

## Future Enhancements (Suggested)

1. **Replace XGBoost with a Temporal Deep‑Learning model** for potentially higher accuracy on non‑linear traffic patterns.
2. **Swap PostgreSQL embeddings for a dedicated vector DB** (e.g., pgvector or Milvus) to improve similarity‑search performance at scale.
3. **Add real‑time traffic streaming** via WebSocket to update the UI dashboard live.
4. **Expose a public RAG‑powered chatbot** for user‑help and documentation queries.

---

*Prepared on 2026‑06‑27.*
