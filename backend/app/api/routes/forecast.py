from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user_optional
from app.db.database import get_db
from app.db.models import Forecast, User
from app.ml.model_loader import model_version
from app.schemas.forecast import ForecastItem, ForecastRequest, ForecastResponse
from app.services.google_maps_service import resolve_place
from app.services.prediction_service import predict_duration

router = APIRouter(tags=["forecast"])


@router.post("/forecast", response_model=ForecastResponse)
def forecast(
    payload: ForecastRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    try:
        o_lat, o_lng, _ = resolve_place(payload.origin)
        d_lat, d_lng, _ = resolve_place(payload.destination)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    reference_time = payload.reference_time or datetime.now()
    items = []
    for horizon in payload.horizons_minutes:
        target_time = reference_time + timedelta(minutes=horizon)
        result = predict_duration(o_lat, o_lng, d_lat, d_lng, payload.transport_mode, target_time)
        items.append(ForecastItem(
            horizon_minutes=horizon,
            target_time=target_time,
            predicted_duration_min=result["predicted_duration_min"],
        ))
        db.add(Forecast(
            user_id=current_user.id if current_user else None,
            desired_arrival_time=target_time,
            horizon_minutes=horizon,
            forecasted_duration_min=result["predicted_duration_min"],
            confidence_score=result["confidence_score"],
            model_version=result["model_version"],
        ))
    db.commit()

    return ForecastResponse(reference_time=reference_time, model_version=model_version(), items=items)
