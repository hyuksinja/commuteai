from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.common import TransportModeEnum


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: str
    home_address: str | None = None
    home_lat: float | None = None
    home_lng: float | None = None
    office_address: str | None = None
    office_lat: float | None = None
    office_lng: float | None = None
    preferred_mode: TransportModeEnum
    default_arrival_time: time
    units: str
    notif_departure: bool
    notif_surge: bool
    notif_weekly: bool
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = None
    home_address: str | None = None
    home_lat: float | None = None
    home_lng: float | None = None
    office_address: str | None = None
    office_lat: float | None = None
    office_lng: float | None = None
    preferred_mode: TransportModeEnum | None = None
    default_arrival_time: time | None = None
    units: str | None = None
    notif_departure: bool | None = None
    notif_surge: bool | None = None
    notif_weekly: bool | None = None
