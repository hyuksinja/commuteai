"""
Google Maps integration for /route and the background traffic collector.

Design: if GOOGLE_MAPS_API_KEY is unset, every function here falls back to a
physics-based mock (haversine distance + mode-aware speed + a time-of-day
congestion multiplier) so the rest of the application — including the
demo/dev/CI environment — never hard-fails on a missing third-party
credential. Swap in a real key via .env and nothing else needs to change.
"""
from datetime import datetime

import httpx

from app.core.config import settings
from app.schemas.common import Place, TransportModeEnum
from app.utils.geo import haversine_km, resolve_address_mock

GOOGLE_MODE_MAP = {
    TransportModeEnum.car: "driving", TransportModeEnum.bike: "bicycling",
    TransportModeEnum.metro: "transit", TransportModeEnum.bus: "transit",
    TransportModeEnum.walk: "walking", TransportModeEnum.mixed: "driving",
}
MOCK_SPEED_KMH = {"car": 22, "bike": 26, "metro": 34, "bus": 16, "walk": 5, "mixed": 24}


def resolve_place(place: Place) -> tuple[float, float, str]:
    """Returns (lat, lng, display_address) for a Place that may only have an address."""
    if place.lat is not None and place.lng is not None:
        return place.lat, place.lng, place.address or f"{place.lat:.4f},{place.lng:.4f}"
    if not place.address:
        raise ValueError("Place must include either lat/lng or an address")
    if settings.GOOGLE_MAPS_API_KEY:
        lat, lng = _geocode_real(place.address)
    else:
        lat, lng = resolve_address_mock(place.address)
    return lat, lng, place.address


def _geocode_real(address: str) -> tuple[float, float]:
    resp = httpx.get(
        "https://maps.googleapis.com/maps/api/geocode/json",
        params={"address": f"{address}, Bengaluru, India", "key": settings.GOOGLE_MAPS_API_KEY},
        timeout=8.0,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "OK" or not data.get("results"):
        raise ValueError(f"Geocoding failed for '{address}': {data.get('status')}")
    loc = data["results"][0]["geometry"]["location"]
    return loc["lat"], loc["lng"]


def _congestion_multiplier(at: datetime, mode: TransportModeEnum) -> float:
    hour = at.hour + at.minute / 60
    sensitivity = {"car": 1.0, "bike": 0.85, "metro": 0.22, "bus": 0.9, "walk": 0.0, "mixed": 0.6}[mode.value]
    bump = 0.9 * _gauss(hour, 9.2, 1.15) + 1.0 * _gauss(hour, 18.6, 1.35)
    if at.weekday() >= 5:
        bump *= 0.35
    return 1 + bump * sensitivity


def _gauss(x, mu, sigma):
    import math
    return math.exp(-((x - mu) ** 2) / (2 * sigma ** 2))


def get_distance_matrix(
    origin: Place, destination: Place, mode: TransportModeEnum, departure_time: datetime | None = None
) -> dict:
    """Returns distance + typical/live duration for a single OD pair + mode."""
    departure_time = departure_time or datetime.now()
    o_lat, o_lng, o_addr = resolve_place(origin)
    d_lat, d_lng, d_addr = resolve_place(destination)

    if settings.GOOGLE_MAPS_API_KEY:
        return _distance_matrix_real(o_lat, o_lng, d_lat, d_lng, mode, departure_time, o_addr, d_addr)
    return _distance_matrix_mock(o_lat, o_lng, d_lat, d_lng, mode, departure_time, o_addr, d_addr)


def _distance_matrix_real(o_lat, o_lng, d_lat, d_lng, mode, departure_time, o_addr, d_addr) -> dict:
    resp = httpx.get(
        "https://maps.googleapis.com/maps/api/distancematrix/json",
        params={
            "origins": f"{o_lat},{o_lng}",
            "destinations": f"{d_lat},{d_lng}",
            "mode": GOOGLE_MODE_MAP[mode],
            "departure_time": int(departure_time.timestamp()),
            "key": settings.GOOGLE_MAPS_API_KEY,
        },
        timeout=8.0,
    )
    resp.raise_for_status()
    data = resp.json()
    element = data["rows"][0]["elements"][0]
    if element.get("status") != "OK":
        raise ValueError(f"Distance Matrix failed: {element.get('status')}")
    return {
        "distance_meters": element["distance"]["value"],
        "duration_seconds": element["duration"]["value"],
        "duration_in_traffic_seconds": element.get("duration_in_traffic", element["duration"])["value"],
        "origin_resolved": Place(address=o_addr, lat=o_lat, lng=o_lng),
        "destination_resolved": Place(address=d_addr, lat=d_lat, lng=d_lng),
        "source": "google_maps",
    }


def _distance_matrix_mock(o_lat, o_lng, d_lat, d_lng, mode, departure_time, o_addr, d_addr) -> dict:
    dist_km = haversine_km(o_lat, o_lng, d_lat, d_lng) * 1.32  # road-network detour factor
    speed = MOCK_SPEED_KMH[mode.value]
    typical_min = (dist_km / speed) * 60
    factor = _congestion_multiplier(departure_time, mode)
    live_min = typical_min * factor
    return {
        "distance_meters": int(dist_km * 1000),
        "duration_seconds": int(typical_min * 60),
        "duration_in_traffic_seconds": int(live_min * 60),
        "origin_resolved": Place(address=o_addr, lat=o_lat, lng=o_lng),
        "destination_resolved": Place(address=d_addr, lat=d_lat, lng=d_lng),
        "source": "mock_estimate",
    }
