from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import Place, TransportModeEnum


class ForecastRequest(BaseModel):
    origin: Place
    destination: Place
    transport_mode: TransportModeEnum = TransportModeEnum.car
    reference_time: datetime | None = Field(None, description="Defaults to now() if omitted")
    horizons_minutes: list[int] = Field(default_factory=lambda: [15, 30, 60, 120])


class ForecastItem(BaseModel):
    horizon_minutes: int
    target_time: datetime
    predicted_duration_min: float


class ForecastResponse(BaseModel):
    reference_time: datetime
    model_version: str
    items: list[ForecastItem]
