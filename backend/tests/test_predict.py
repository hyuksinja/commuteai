KORAMANGALA = {"lat": 12.9352, "lng": 77.6146}
WHITEFIELD = {"lat": 12.9698, "lng": 77.7500}


def test_predict_returns_positive_duration(client):
    resp = client.post("/api/v1/predict", json={
        "origin": KORAMANGALA, "destination": WHITEFIELD, "transport_mode": "car",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["predicted_duration_min"] > 0
    assert body["predicted_distance_km"] > 0
    assert 0 <= body["confidence_score"] <= 1
    assert body["model_version"]


def test_predict_rejects_missing_place_info(client):
    resp = client.post("/api/v1/predict", json={
        "origin": {}, "destination": WHITEFIELD, "transport_mode": "car",
    })
    assert resp.status_code == 400


def test_route_mock_fallback_when_no_api_key(client):
    resp = client.post("/api/v1/route", json={
        "origin": {"address": "Koramangala"}, "destination": {"address": "Whitefield"}, "transport_mode": "car",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["source"] == "mock_estimate"
    assert body["distance_km"] > 0
    assert body["duration_in_traffic_min"] >= body["duration_typical_min"]


def test_forecast_returns_one_item_per_horizon(client):
    horizons = [15, 30, 60]
    resp = client.post("/api/v1/forecast", json={
        "origin": KORAMANGALA, "destination": WHITEFIELD, "transport_mode": "car", "horizons_minutes": horizons,
    })
    assert resp.status_code == 200
    body = resp.json()
    assert [item["horizon_minutes"] for item in body["items"]] == horizons
    assert all(item["predicted_duration_min"] > 0 for item in body["items"])
