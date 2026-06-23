from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import Place, TransportModeEnum


class PredictRequest(BaseModel):
    origin: Place
    destination: Place
    transport_mode: TransportModeEnum = TransportModeEnum.car
    departure_time: datetime | None = Field(
        None, description="Defaults to now() if omitted"
    )


class PredictResponse(BaseModel):
    departure_time: datetime
    predicted_duration_min: float
    predicted_distance_km: float
    confidence_score: float
    model_version: str
