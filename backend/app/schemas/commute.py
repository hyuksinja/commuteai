from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import TransportModeEnum


class SaveCommuteRequest(BaseModel):
    label: str | None = Field(None, max_length=120)
    origin_address: str = Field(..., max_length=255)
    origin_lat: float = Field(..., ge=-90, le=90)
    origin_lng: float = Field(..., ge=-180, le=180)
    destination_address: str = Field(..., max_length=255)
    destination_lat: float = Field(..., ge=-90, le=90)
    destination_lng: float = Field(..., ge=-180, le=180)
    transport_mode: TransportModeEnum = TransportModeEnum.car
    desired_arrival_time: time
    is_default: bool = False


class CommuteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    label: str | None
    origin_address: str
    origin_lat: float
    origin_lng: float
    destination_address: str
    destination_lat: float
    destination_lng: float
    transport_mode: TransportModeEnum
    desired_arrival_time: time
    distance_km: float | None
    is_default: bool
    created_at: datetime
