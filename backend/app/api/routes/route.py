from fastapi import APIRouter, HTTPException

from app.schemas.route import RouteRequest, RouteResponse
from app.services.google_maps_service import get_distance_matrix

router = APIRouter(tags=["route"])


@router.post("/route", response_model=RouteResponse)
def route(payload: RouteRequest):
    try:
        result = get_distance_matrix(payload.origin, payload.destination, payload.transport_mode)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return RouteResponse(
        distance_km=round(result["distance_meters"] / 1000, 2),
        duration_typical_min=round(result["duration_seconds"] / 60, 1),
        duration_in_traffic_min=round(result["duration_in_traffic_seconds"] / 60, 1),
        origin_resolved=result["origin_resolved"],
        destination_resolved=result["destination_resolved"],
        source=result["source"],
    )
