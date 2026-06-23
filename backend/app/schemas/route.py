from pydantic import BaseModel

from app.schemas.common import Place, TransportModeEnum


class RouteRequest(BaseModel):
    origin: Place
    destination: Place
    transport_mode: TransportModeEnum = TransportModeEnum.car


class RouteResponse(BaseModel):
    distance_km: float
    duration_typical_min: float
    duration_in_traffic_min: float
    origin_resolved: Place
    destination_resolved: Place
    source: str  # "google_maps" or "mock_estimate"
