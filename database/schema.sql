-- ============================================================================
-- CommuteAI — PostgreSQL Schema
-- Traffic Prediction & Departure Recommendation Platform
-- ============================================================================
-- Run with:  psql -U commuteai -d commuteai -f database/schema.sql
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS vector;

-- ----------------------------------------------------------------------------
-- ENUM TYPES
-- ----------------------------------------------------------------------------
DO $$ BEGIN
    CREATE TYPE transport_mode AS ENUM ('car', 'bike', 'metro', 'bus', 'walk', 'mixed');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
    CREATE TYPE notification_type AS ENUM ('departure_alert', 'traffic_surge', 'traffic_easing', 'holiday_notice', 'weekly_summary', 'system');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
    CREATE TYPE notification_channel AS ENUM ('push', 'email', 'sms', 'in_app');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- ----------------------------------------------------------------------------
-- USERS
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name           VARCHAR(120)        NOT NULL,
    email               VARCHAR(255)        NOT NULL UNIQUE,
    password_hash       VARCHAR(255)        NOT NULL,
    phone_number        VARCHAR(20),
    home_address        VARCHAR(255),
    home_lat            DOUBLE PRECISION,
    home_lng            DOUBLE PRECISION,
    office_address      VARCHAR(255),
    office_lat          DOUBLE PRECISION,
    office_lng          DOUBLE PRECISION,
    preferred_mode       transport_mode      NOT NULL DEFAULT 'car',
    default_arrival_time TIME               NOT NULL DEFAULT '09:00:00',
    units               VARCHAR(8)          NOT NULL DEFAULT 'km',
    notif_departure     BOOLEAN             NOT NULL DEFAULT TRUE,
    notif_surge         BOOLEAN             NOT NULL DEFAULT TRUE,
    notif_weekly        BOOLEAN             NOT NULL DEFAULT FALSE,
    is_active           BOOLEAN             NOT NULL DEFAULT TRUE,
    company_id          UUID,                              -- nullable: supports B2B company-managed commuters
    created_at          TIMESTAMPTZ         NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ         NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);
CREATE INDEX IF NOT EXISTS idx_users_company ON users (company_id);

-- ----------------------------------------------------------------------------
-- COMMUTES  (a saved origin/destination/mode pair a user predicts & tracks)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS commutes (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    label               VARCHAR(120),                       -- e.g. "Home to Office"
    origin_address      VARCHAR(255) NOT NULL,
    origin_lat          DOUBLE PRECISION NOT NULL,
    origin_lng          DOUBLE PRECISION NOT NULL,
    destination_address VARCHAR(255) NOT NULL,
    destination_lat     DOUBLE PRECISION NOT NULL,
    destination_lng     DOUBLE PRECISION NOT NULL,
    transport_mode       transport_mode NOT NULL DEFAULT 'car',
    desired_arrival_time TIME NOT NULL,
    distance_km         DOUBLE PRECISION,
    is_default          BOOLEAN NOT NULL DEFAULT FALSE,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_commutes_user ON commutes (user_id);
CREATE INDEX IF NOT EXISTS idx_commutes_active ON commutes (user_id, is_active);

-- ----------------------------------------------------------------------------
-- TRAFFIC_DATA  (raw samples collected from Google Maps Distance Matrix every
-- 15 minutes by the background collector job — the ML pipeline's source data)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS traffic_data (
    id                  BIGSERIAL PRIMARY KEY,
    commute_id          UUID REFERENCES commutes (id) ON DELETE SET NULL,
    origin_lat          DOUBLE PRECISION NOT NULL,
    origin_lng          DOUBLE PRECISION NOT NULL,
    destination_lat     DOUBLE PRECISION NOT NULL,
    destination_lng     DOUBLE PRECISION NOT NULL,
    transport_mode       transport_mode NOT NULL,
    distance_meters     INTEGER NOT NULL,
    duration_seconds    INTEGER NOT NULL,            -- typical/free-flow duration
    duration_in_traffic_seconds INTEGER NOT NULL,    -- live traffic-aware duration
    weather_condition   VARCHAR(40),                 -- clear, rain, overcast, etc.
    temperature_celsius REAL,
    is_holiday          BOOLEAN NOT NULL DEFAULT FALSE,
    is_special_event    BOOLEAN NOT NULL DEFAULT FALSE,
    source              VARCHAR(30) NOT NULL DEFAULT 'google_maps',
    collected_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_traffic_collected_at ON traffic_data (collected_at);
CREATE INDEX IF NOT EXISTS idx_traffic_commute ON traffic_data (commute_id, collected_at);
CREATE INDEX IF NOT EXISTS idx_traffic_mode ON traffic_data (transport_mode);
-- Speeds up "give me everything for this OD pair" queries used by feature engineering
CREATE INDEX IF NOT EXISTS idx_traffic_geo ON traffic_data (origin_lat, origin_lng, destination_lat, destination_lng);

-- ----------------------------------------------------------------------------
-- PREDICTIONS  (point-in-time travel-duration predictions returned by /predict)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS predictions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID REFERENCES users (id) ON DELETE CASCADE,
    commute_id          UUID REFERENCES commutes (id) ON DELETE SET NULL,
    requested_departure  TIMESTAMPTZ NOT NULL,
    predicted_duration_min  REAL NOT NULL,
    predicted_distance_km   REAL,
    model_version       VARCHAR(40) NOT NULL,
    confidence_score    REAL,                        -- 0-1
    features_json       JSONB,                       -- snapshot of model inputs
    actual_duration_min REAL,                         -- filled in later for accuracy tracking
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_predictions_user ON predictions (user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_predictions_commute ON predictions (commute_id);

-- ----------------------------------------------------------------------------
-- FORECASTS  (multi-horizon forecast + departure recommendation snapshots
-- returned by /forecast and /recommendation)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS forecasts (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID REFERENCES users (id) ON DELETE CASCADE,
    commute_id          UUID REFERENCES commutes (id) ON DELETE SET NULL,
    desired_arrival_time TIMESTAMPTZ NOT NULL,
    horizon_minutes     INTEGER NOT NULL,             -- 15 / 30 / 60 / 120
    forecasted_duration_min REAL NOT NULL,
    recommended_departure   TIMESTAMPTZ,
    recommended_duration_min REAL,
    time_saved_min       REAL,
    confidence_score     REAL,
    model_version        VARCHAR(40) NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_forecasts_user ON forecasts (user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_forecasts_commute_horizon ON forecasts (commute_id, horizon_minutes);

-- ----------------------------------------------------------------------------
-- NOTIFICATIONS
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS notifications (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    commute_id          UUID REFERENCES commutes (id) ON DELETE SET NULL,
    type                notification_type NOT NULL,
    channel             notification_channel NOT NULL DEFAULT 'in_app',
    title               VARCHAR(150) NOT NULL,
    message             VARCHAR(500) NOT NULL,
    is_read             BOOLEAN NOT NULL DEFAULT FALSE,
    scheduled_for        TIMESTAMPTZ,
    sent_at             TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications (user_id, is_read, created_at);

-- ----------------------------------------------------------------------------
-- ANALYTICS  (pre-aggregated daily rollups per user/commute for fast dashboard
-- and /analytics reads — populated by a nightly aggregation job)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS analytics (
    id                  BIGSERIAL PRIMARY KEY,
    user_id             UUID NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    commute_id          UUID REFERENCES commutes (id) ON DELETE SET NULL,
    period_date         DATE NOT NULL,                -- the day this rollup describes
    trips_count         INTEGER NOT NULL DEFAULT 0,
    avg_duration_min    REAL,
    avg_optimized_duration_min REAL,
    minutes_saved       REAL NOT NULL DEFAULT 0,
    on_time_rate        REAL,                          -- 0-1
    dominant_mode        transport_mode,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, commute_id, period_date)
);
CREATE INDEX IF NOT EXISTS idx_analytics_user_period ON analytics (user_id, period_date);

-- ----------------------------------------------------------------------------
-- DOCUMENT EMBEDDINGS (RAG)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS document_embeddings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source VARCHAR(255) NOT NULL,
    text TEXT NOT NULL,
    metadata JSONB,
    embedding vector(1536) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_document_embeddings_embedding ON document_embeddings USING ivfflat (embedding vector_cosine_ops);

-- ----------------------------------------------------------------------------
-- updated_at auto-touch trigger (users, commutes)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION set_updated_at() RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_users_updated_at ON users;
CREATE TRIGGER trg_users_updated_at BEFORE UPDATE ON users
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_commutes_updated_at ON commutes;
CREATE TRIGGER trg_commutes_updated_at BEFORE UPDATE ON commutes
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();
