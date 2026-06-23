"""
Weather lookup used to populate the `weather_code` / `temperature_celsius`
features at prediction time.

This is intentionally a thin, swappable service: production deployments
would call a real weather API (Open-Meteo, OpenWeatherMap, etc.) keyed by
the origin coordinates and forecasted time. Since outbound network access
varies by deployment environment, this defaults to a seasonal mock so the
rest of the system never breaks on a missing API key — exactly the same
fallback pattern used by google_maps_service.py.
"""
from datetime import datetime
import math


def get_weather(lat: float, lng: float, at: datetime) -> dict:
    """Returns {'weather_code': 0|1|2, 'temperature_celsius': float}.

    0 = clear, 1 = rain, 2 = overcast. The mock models Bengaluru's monsoon
    season (June-September) as having a meaningfully higher rain chance.
    """
    month = at.month
    monsoon = 6 <= month <= 9
    # deterministic "randomness" so repeated calls for the same hour agree —
    # useful for caching and for tests
    seed = (at.timetuple().tm_yday * 31 + at.hour * 7) % 100
    rain_threshold = 38 if monsoon else 12
    if seed < rain_threshold:
        code = 1
    elif seed < rain_threshold + 20:
        code = 2
    else:
        code = 0

    base_temp = 24 + 4 * math.sin((month - 4) / 12 * 2 * math.pi)
    temp = round(base_temp + (2 if code == 0 else -1.5), 1)

    return {"weather_code": code, "temperature_celsius": temp, "source": "seasonal_mock"}
