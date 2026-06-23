"""
Server-side departure recommendation engine.

This is the same idea as the `recommend()` function in the interactive
frontend demo, except every candidate departure time is scored by the real
trained model (via prediction_service.predict_duration) instead of a
client-side JS heuristic. It powers GET /recommendation.
"""
from datetime import datetime, timedelta

from app.schemas.common import TransportModeEnum
from app.services.prediction_service import predict_duration


def recommend_departure(
    origin_lat: float, origin_lng: float, destination_lat: float, destination_lng: float,
    mode: TransportModeEnum, desired_arrival: datetime,
    search_window_minutes: int = 90, step_minutes: int = 5,
) -> dict:
    candidates = []
    for lead in range(search_window_minutes, -1, -step_minutes):
        dep = desired_arrival - timedelta(minutes=lead)
        pred = predict_duration(origin_lat, origin_lng, destination_lat, destination_lng, mode, dep)
        arrival = dep + timedelta(minutes=pred["predicted_duration_min"])
        candidates.append({
            "lead": lead, "departure": dep, "arrival": arrival,
            "duration_min": pred["predicted_duration_min"], "confidence": pred["confidence_score"],
        })

    grace = timedelta(minutes=2)
    feasible = [c for c in candidates if c["arrival"] <= desired_arrival + grace]
    pool = feasible if feasible else candidates

    best = pool[0]
    for c in pool:
        if c["duration_min"] < best["duration_min"] - 0.5:
            best = c
        elif abs(c["duration_min"] - best["duration_min"]) < 0.5 and c["departure"] > best["departure"]:
            best = c

    avg_duration = sum(c["duration_min"] for c in candidates) / len(candidates)
    naive = min(candidates, key=lambda c: abs(c["lead"] - avg_duration))

    time_saved = max(0.0, round(naive["duration_min"] - best["duration_min"], 1))

    neighbors = [c for c in candidates if abs(c["lead"] - best["lead"]) <= 10]
    avg_confidence = sum(c["confidence"] for c in neighbors) / len(neighbors)

    alt_pool = [c for c in candidates if c["lead"] != best["lead"] and c["lead"] % 15 == 0]
    alternatives = sorted(alt_pool, key=lambda c: c["duration_min"])[:3]
    alternatives = sorted(alternatives, key=lambda c: c["departure"], reverse=True)

    return {
        "desired_arrival_time": desired_arrival,
        "recommended_departure": best["departure"],
        "expected_arrival": best["arrival"],
        "expected_duration_min": best["duration_min"],
        "naive_duration_min": naive["duration_min"],
        "time_saved_min": time_saved,
        "confidence_score": round(avg_confidence, 3),
        "alternatives": [
            {"departure_time": a["departure"], "arrival_time": a["arrival"], "predicted_duration_min": a["duration_min"]}
            for a in alternatives
        ],
    }
