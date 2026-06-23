"""
Runs on a fixed interval (TRAFFIC_COLLECTION_INTERVAL_MINUTES) via the
APScheduler instance started in app/main.py. Polls Google Maps (or the mock
fallback) for every actively-saved commute plus a small seed list of common
Bengaluru routes, and appends a row to `traffic_data` for each.

This is exactly the data source ml-pipeline/scripts/01_generate_synthetic_data.py
stands in for before enough real history has accumulated — once this job has
run for a few weeks, point the training pipeline at a real export of this
table instead of the synthetic generator.
"""
import logging

from app.db.database import SessionLocal
from app.db.models import Commute, TrafficData
from app.schemas.common import Place, TransportModeEnum
from app.services.google_maps_service import get_distance_matrix

logger = logging.getLogger("commuteai.traffic_collector")

# Seed routes so the collector has data to gather even before any user signs up.
SEED_ROUTES = [
    {"origin": (12.9352, 77.6146), "destination": (12.9698, 77.7500), "mode": TransportModeEnum.car},   # Koramangala -> Whitefield
    {"origin": (12.9719, 77.6412), "destination": (12.8452, 77.6602), "mode": TransportModeEnum.car},   # Indiranagar -> Electronic City
    {"origin": (12.9569, 77.6974), "destination": (12.9758, 77.6045), "mode": TransportModeEnum.metro}, # Marathahalli -> MG Road
    {"origin": (13.0358, 77.5970), "destination": (12.9352, 77.6146), "mode": TransportModeEnum.bike},  # Hebbal -> Koramangala
]


def collect_traffic_snapshot():
    db = SessionLocal()
    written = 0
    try:
        commutes = db.query(Commute).filter(Commute.is_active == True).all()  # noqa: E712
        targets = [
            {
                "origin": (c.origin_lat, c.origin_lng), "destination": (c.destination_lat, c.destination_lng),
                "mode": TransportModeEnum(c.transport_mode.value), "commute_id": c.id,
            }
            for c in commutes
        ] or [{**r, "commute_id": None} for r in SEED_ROUTES]

        for t in targets:
            origin = Place(lat=t["origin"][0], lng=t["origin"][1])
            destination = Place(lat=t["destination"][0], lng=t["destination"][1])
            try:
                result = get_distance_matrix(origin, destination, t["mode"])
            except Exception as e:  # noqa: BLE001 - never let one bad route stop the whole collection cycle
                logger.warning("Skipping route after error: %s", e)
                continue

            db.add(TrafficData(
                commute_id=t.get("commute_id"),
                origin_lat=t["origin"][0], origin_lng=t["origin"][1],
                destination_lat=t["destination"][0], destination_lng=t["destination"][1],
                transport_mode=t["mode"].value,
                distance_meters=result["distance_meters"],
                duration_seconds=result["duration_seconds"],
                duration_in_traffic_seconds=result["duration_in_traffic_seconds"],
                source=result["source"],
            ))
            written += 1

        db.commit()
        logger.info("Traffic collector wrote %d rows", written)
    finally:
        db.close()
    return written
