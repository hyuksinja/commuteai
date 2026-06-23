from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import Place, TransportModeEnum


class RecommendationRequest(BaseModel):
    """Used internally to pass parsed query params into the recommendation engine."""
    origin: Place
    destination: Place
    transport_mode: TransportModeEnum = TransportModeEnum.car
    desired_arrival_time: datetime
    search_window_minutes: int = Field(90, ge=15, le=180)
    step_minutes: int = Field(5, ge=1, le=30)


class AlternativeWindow(BaseModel):
    departure_time: datetime
    arrival_time: datetime
    predicted_duration_min: float


class RecommendationResponse(BaseModel):
    desired_arrival_time: datetime
    recommended_departure: datetime
    expected_arrival: datetime
    expected_duration_min: float
    naive_duration_min: float
    time_saved_min: float
    confidence_score: float
    model_version: str
    alternatives: list[AlternativeWindow]
