import math

# Known Bengaluru locality centroids — used to resolve a free-text address to
# coordinates when no Google Maps API key is configured (mock/dev mode).
# In production with a real GOOGLE_MAPS_API_KEY, the Geocoding API is used
# instead and this dict is never consulted.
KNOWN_LOCALITIES = {
    "koramangala": (12.9352, 77.6146), "whitefield": (12.9698, 77.7500),
    "indiranagar": (12.9719, 77.6412), "marathahalli": (12.9569, 77.6974),
    "mg road": (12.9758, 77.6045), "hsr layout": (12.9116, 77.6389),
    "btm layout": (12.9166, 77.6101), "jayanagar": (12.9250, 77.5938),
    "electronic city": (12.8452, 77.6602), "hebbal": (13.0358, 77.5970),
    "yelahanka": (13.1007, 77.5963), "rajajinagar": (12.9915, 77.5530),
}
BENGALURU_CENTER = (12.9716, 77.5946)


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(d_lambda / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def resolve_address_mock(address: str) -> tuple[float, float]:
    """Best-effort offline geocoding against known Bengaluru localities.
    Falls back to the city center if nothing matches."""
    needle = address.strip().lower()
    for name, coords in KNOWN_LOCALITIES.items():
        if name in needle or needle in name:
            return coords
    return BENGALURU_CENTER
