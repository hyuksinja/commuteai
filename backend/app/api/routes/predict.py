from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user_optional
from app.db.database import get_db
from app.db.models import Prediction, User
from app.schemas.predict import PredictRequest, PredictResponse
from app.services.google_maps_service import resolve_place
from app.services.prediction_service import predict_duration

router = APIRouter(tags=["predict"])


@router.post("/predict", response_model=PredictResponse)
def predict(
    payload: PredictRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    try:
        o_lat, o_lng, _ = resolve_place(payload.origin)
        d_lat, d_lng, _ = resolve_place(payload.destination)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    departure_time = payload.departure_time or datetime.now()
    result = predict_duration(o_lat, o_lng, d_lat, d_lng, payload.transport_mode, departure_time)

    prediction = Prediction(
        user_id=current_user.id if current_user else None,
        requested_departure=departure_time,
        predicted_duration_min=result["predicted_duration_min"],
        predicted_distance_km=result["predicted_distance_km"],
        model_version=result["model_version"],
        confidence_score=result["confidence_score"],
        features_json={
            "origin": {"lat": o_lat, "lng": o_lng},
            "destination": {"lat": d_lat, "lng": d_lng},
            "transport_mode": payload.transport_mode.value,
        },
    )
    db.add(prediction)
    db.commit()

    return PredictResponse(departure_time=departure_time, **result)
