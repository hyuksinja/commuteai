# API Specification

Base URL: `http://localhost:8000/api/v1` (or your deployed host)
Interactive docs (auto-generated OpenAPI): `http://localhost:8000/docs`

Auth: Bearer JWT in the `Authorization` header. Obtained from `/auth/login`. Tokens last `ACCESS_TOKEN_EXPIRE_MINUTES` (default 24h).

---

## Auth

### `POST /auth/register`
Create an account. Body: `{ full_name, email, password, home_address?, office_address?, preferred_mode?, default_arrival_time? }`. Returns the created `UserOut`.

### `POST /auth/login`
OAuth2 password flow — form-encoded body `username` (email) + `password`. Returns `{ access_token, token_type, expires_in_minutes, user_id }`.

---

## Users

### `GET /users/me` 🔒
Returns the current user's profile.

### `PATCH /users/me` 🔒
Partial update of profile fields (home/office address, preferred mode, default arrival time, units, notification toggles).

---

## Prediction

### `POST /predict`
Body: `{ origin: Place, destination: Place, transport_mode, departure_time? }`. `Place` is `{ address? }` or `{ lat, lng }`. Returns predicted duration, distance, confidence, and model version. Works without auth; if a token is supplied the prediction is attributed to that user and logged to history.

### `POST /route`
Body: `{ origin, destination, transport_mode }`. Distance + typical/live duration. Uses Google Maps if `GOOGLE_MAPS_API_KEY` is set, otherwise a physics-based mock (response `source` field tells you which).

### `POST /forecast`
Body: `{ origin, destination, transport_mode, reference_time?, horizons_minutes? }` (default horizons: 15/30/60/120). Returns one prediction per horizon.

---

## Recommendation

### `GET /recommendation` 🔒
Query params: `desired_arrival_time` (ISO datetime, required), then either `commute_id` OR (`origin_lat`/`origin_lng` + `destination_lat`/`destination_lng` or `origin_address`/`destination_address`), plus `transport_mode`, `search_window_minutes` (default 90), `step_minutes` (default 5).

Scans candidate departure times across the search window, scores each with the trained model, and returns the optimal one plus up to 3 alternatives.

---

## Commutes

### `POST /save-commute` 🔒
Body: `{ label?, origin_address, origin_lat, origin_lng, destination_address, destination_lat, destination_lng, transport_mode, desired_arrival_time, is_default? }`. Persists a named route for reuse via `commute_id`.

---

## Analytics & History

### `GET /analytics` 🔒
Query: `days` (default 30). Returns daily rollups, totals, and mode breakdown from the `analytics` table. If the nightly aggregator hasn't run yet, returns an honest empty response with a `note` explaining why — never fabricated numbers.

### `GET /history` 🔒
Query: `limit` (default 20), `offset` (default 0). Paginated log of past `/predict` calls for the current user.

---

## Health

### `GET /health`
No auth, no prefix. `{ status: "ok", env: "development" }`.

---

🔒 = requires `Authorization: Bearer <token>`
