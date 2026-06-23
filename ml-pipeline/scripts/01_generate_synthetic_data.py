"""
01_generate_synthetic_data.py
==============================
Generates a synthetic but behaviourally-realistic traffic dataset that
stands in for what `backend/app/jobs/traffic_collector.py` would have
accumulated from the Google Maps Distance Matrix API over several months
of production operation (one sample every 15-60 minutes per route/mode).

This script exists so the model training pipeline is runnable on day one,
before real historical data has been collected. The schema of the output
CSV exactly matches the `traffic_data` Postgres table, so swapping this
file for a real export of that table is a drop-in replacement — nothing
downstream needs to change.

Output: ml-pipeline/data/raw_traffic_data.csv
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

RNG = np.random.default_rng(42)

# ---------------------------------------------------------------------------
# Bengaluru locality coordinates (approximate locality centroids)
# ---------------------------------------------------------------------------
AREAS = {
    "koramangala":      (12.9352, 77.6146),
    "whitefield":       (12.9698, 77.7500),
    "indiranagar":      (12.9719, 77.6412),
    "marathahalli":     (12.9569, 77.6974),
    "mg_road":          (12.9758, 77.6045),
    "hsr_layout":       (12.9116, 77.6389),
    "btm_layout":       (12.9166, 77.6101),
    "jayanagar":        (12.9250, 77.5938),
    "electronic_city":  (12.8452, 77.6602),
    "hebbal":           (13.0358, 77.5970),
    "yelahanka":        (13.1007, 77.5963),
    "rajajinagar":      (12.9915, 77.5530),
}

ROUTES = [
    ("koramangala", "whitefield"), ("whitefield", "koramangala"),
    ("indiranagar", "electronic_city"), ("hsr_layout", "hebbal"),
    ("marathahalli", "mg_road"), ("btm_layout", "whitefield"),
    ("jayanagar", "indiranagar"), ("rajajinagar", "electronic_city"),
    ("yelahanka", "mg_road"), ("hebbal", "koramangala"),
    ("electronic_city", "koramangala"), ("mg_road", "whitefield"),
    ("indiranagar", "hsr_layout"), ("btm_layout", "hebbal"),
    ("whitefield", "electronic_city"),
]

# avg effective speed in Bengaluru traffic conditions, km/h
MODE_SPEED = {"car": 22, "bike": 26, "metro": 34, "bus": 16, "walk": 5, "mixed": 24}
# how exposed a mode is to road congestion (0 = unaffected, 1 = fully exposed)
MODE_SENSITIVITY = {"car": 1.0, "bike": 0.85, "metro": 0.22, "bus": 0.9, "walk": 0.0, "mixed": 0.6}
MODES = list(MODE_SPEED.keys())

HOLIDAYS = {  # India / Karnataka public holidays touching the sample window
    "2026-01-26", "2026-03-04", "2026-04-14", "2026-05-01",
    "2026-08-15", "2026-09-05", "2026-10-02", "2026-11-08", "2026-12-25",
}


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlambda / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def peak_bump(hour_decimal, center, width, height):
    d = hour_decimal - center
    return height * np.exp(-(d ** 2) / (2 * width ** 2))


def congestion_factor(ts: datetime, mode: str, rain: bool, holiday: bool):
    hour = ts.hour + ts.minute / 60
    weekend = ts.weekday() >= 5  # Sat=5, Sun=6
    bump = peak_bump(hour, 9.2, 1.15, 0.9) + peak_bump(hour, 18.6, 1.35, 1.0)
    if weekend:
        bump *= 0.35
    if holiday:
        bump *= 0.55
    factor = 1 + bump * MODE_SENSITIVITY[mode]
    if rain:
        rain_mult = {"car": 1.18, "bike": 1.32, "metro": 1.05, "bus": 1.22, "walk": 1.4, "mixed": 1.2}[mode]
        factor *= rain_mult
    # small measurement noise so rows aren't perfectly deterministic
    factor *= RNG.normal(loc=1.0, scale=0.04)
    return max(factor, 0.6)


def generate():
    rows = []
    start_date = datetime(2026, 3, 1)
    n_days = 105  # ~3.5 months of synthetic history
    hours = list(range(6, 23))  # one sample per hour, 06:00-22:00, per route/mode

    # one weather state (rain / no rain) drawn per calendar day, not per row —
    # weather doesn't flip minute to minute
    daily_rain = {d: bool(RNG.random() < 0.16) for d in range(n_days)}
    daily_temp = {d: round(float(RNG.normal(27, 2.5)), 1) for d in range(n_days)}

    for day_offset in range(n_days):
        ts_date = start_date + timedelta(days=day_offset)
        rain = daily_rain[day_offset]
        temp = daily_temp[day_offset]
        holiday = ts_date.strftime("%Y-%m-%d") in HOLIDAYS
        special_event = bool(RNG.random() < 0.01)  # rare: concert/match/procession

        for origin, dest in ROUTES:
            o_lat, o_lng = AREAS[origin]
            d_lat, d_lng = AREAS[dest]
            dist_km = haversine_km(o_lat, o_lng, d_lat, d_lng) * 1.32  # road-network detour factor

            for mode in MODES:
                for hour in hours:
                    minute = int(RNG.choice([0, 15, 30, 45]))
                    ts = ts_date.replace(hour=hour, minute=minute, second=0, microsecond=0)

                    base_min = (dist_km / MODE_SPEED[mode]) * 60
                    factor = congestion_factor(ts, mode, rain, holiday)
                    if special_event:
                        factor *= 1.25
                    duration_in_traffic_min = max(3.0, base_min * factor)
                    duration_typical_min = base_min * (1.05 if mode != "walk" else 1.0)

                    rows.append({
                        "commute_label": f"{origin}__{dest}",
                        "origin_lat": o_lat, "origin_lng": o_lng,
                        "destination_lat": d_lat, "destination_lng": d_lng,
                        "transport_mode": mode,
                        "distance_meters": int(dist_km * 1000),
                        "duration_seconds": int(duration_typical_min * 60),
                        "duration_in_traffic_seconds": int(duration_in_traffic_min * 60),
                        "weather_condition": "rain" if rain else "clear",
                        "temperature_celsius": temp,
                        "is_holiday": holiday,
                        "is_special_event": special_event,
                        "source": "synthetic_seed",
                        "collected_at": ts.isoformat(),
                    })

    df = pd.DataFrame(rows)
    return df


if __name__ == "__main__":
    df = generate()
    out_path = "/home/claude/commuteai/ml-pipeline/data/raw_traffic_data.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df):,} rows -> {out_path}")
    print(df.head(3).to_string())
    print("\nRoute/mode coverage:")
    print(df.groupby(["transport_mode"]).size())
