from datetime import datetime, timedelta

KORAMANGALA = {"lat": 12.9352, "lng": 77.6146}
WHITEFIELD = {"lat": 12.9698, "lng": 77.7500}


def test_recommendation_requires_auth(client):
    resp = client.get("/api/v1/recommendation", params={
        "desired_arrival_time": "2026-06-19T09:00:00",
        "origin_lat": KORAMANGALA["lat"], "origin_lng": KORAMANGALA["lng"],
        "destination_lat": WHITEFIELD["lat"], "destination_lng": WHITEFIELD["lng"],
    })
    assert resp.status_code == 401


def test_recommendation_picks_a_feasible_departure(client, auth_headers):
    desired_arrival = (datetime.now() + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    resp = client.get("/api/v1/recommendation", headers=auth_headers, params={
        "desired_arrival_time": desired_arrival.isoformat(),
        "origin_lat": KORAMANGALA["lat"], "origin_lng": KORAMANGALA["lng"],
        "destination_lat": WHITEFIELD["lat"], "destination_lng": WHITEFIELD["lng"],
        "transport_mode": "car",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["expected_duration_min"] > 0
    assert body["time_saved_min"] >= 0
    assert len(body["alternatives"]) <= 3
    recommended_dep = datetime.fromisoformat(body["recommended_departure"])
    assert recommended_dep <= desired_arrival


def test_save_commute_then_history_reflects_predictions(client, auth_headers):
    save_resp = client.post("/api/v1/save-commute", headers=auth_headers, json={
        "label": "Home to Office",
        "origin_address": "Koramangala", "origin_lat": KORAMANGALA["lat"], "origin_lng": KORAMANGALA["lng"],
        "destination_address": "Whitefield", "destination_lat": WHITEFIELD["lat"], "destination_lng": WHITEFIELD["lng"],
        "transport_mode": "car", "desired_arrival_time": "09:00:00", "is_default": True,
    })
    assert save_resp.status_code == 201
    assert save_resp.json()["distance_km"] > 0

    predict_resp = client.post("/api/v1/predict", headers=auth_headers, json={
        "origin": KORAMANGALA, "destination": WHITEFIELD, "transport_mode": "car",
    })
    assert predict_resp.status_code == 200

    history_resp = client.get("/api/v1/history", headers=auth_headers)
    assert history_resp.status_code == 200
    body = history_resp.json()
    assert body["total"] >= 1
    assert body["items"][0]["predicted_duration_min"] > 0


def test_analytics_is_honest_about_empty_data(client, auth_headers):
    resp = client.get("/api/v1/analytics", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_trips"] == 0
    assert body["note"] is not None
