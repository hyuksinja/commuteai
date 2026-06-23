from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import Commute, Forecast, User
from app.ml.model_loader import model_version
from app.schemas.common import Place, TransportModeEnum
from app.schemas.recommendation import RecommendationResponse
from app.services.google_maps_service import resolve_place
from app.services.recommendation_engine import recommend_departure

router = APIRouter(tags=["recommendation"])


@router.get("/recommendation", response_model=RecommendationResponse)
def recommendation(
    desired_arrival_time: datetime = Query(..., description="ISO 8601 datetime, e.g. 2026-06-19T09:00:00"),
    commute_id: UUID | None = Query(None, description="Use a previously saved commute"),
    origin_address: str | None = Query(None),
    origin_lat: float | None = Query(None),
    origin_lng: float | None = Query(None),
    destination_address: str | None = Query(None),
    destination_lat: float | None = Query(None),
    destination_lng: float | None = Query(None),
    transport_mode: TransportModeEnum = Query(TransportModeEnum.car),
    search_window_minutes: int = Query(90, ge=15, le=180),
    step_minutes: int = Query(5, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if commute_id is not None:
        commute = db.query(Commute).filter(Commute.id == commute_id, Commute.user_id == current_user.id).first()
        if commute is None:
            raise HTTPException(status_code=404, detail="Commute not found")
        o_lat, o_lng = commute.origin_lat, commute.origin_lng
        d_lat, d_lng = commute.destination_lat, commute.destination_lng
        transport_mode = TransportModeEnum(commute.transport_mode.value)
    else:
        if origin_lat is None and not origin_address:
            raise HTTPException(status_code=400, detail="Provide commute_id, or origin_lat/lng, or origin_address")
        if destination_lat is None and not destination_address:
            raise HTTPException(status_code=400, detail="Provide commute_id, or destination_lat/lng, or destination_address")
        o_lat, o_lng, _ = resolve_place(Place(address=origin_address, lat=origin_lat, lng=origin_lng))
        d_lat, d_lng, _ = resolve_place(Place(address=destination_address, lat=destination_lat, lng=destination_lng))

    result = recommend_departure(
        o_lat, o_lng, d_lat, d_lng, transport_mode, desired_arrival_time,
        search_window_minutes=search_window_minutes, step_minutes=step_minutes,
    )

    db.add(Forecast(
        user_id=current_user.id,
        commute_id=commute_id,
        desired_arrival_time=desired_arrival_time,
        horizon_minutes=0,
        forecasted_duration_min=result["expected_duration_min"],
        recommended_departure=result["recommended_departure"],
        recommended_duration_min=result["expected_duration_min"],
        time_saved_min=result["time_saved_min"],
        confidence_score=result["confidence_score"],
        model_version=model_version(),
    ))
    db.commit()

    return RecommendationResponse(model_version=model_version(), **result)
