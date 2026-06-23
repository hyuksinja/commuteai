from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.common import TransportModeEnum


class HistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    commute_id: UUID | None
    requested_departure: datetime
    predicted_duration_min: float
    actual_duration_min: float | None
    model_version: str
    confidence_score: float | None
    created_at: datetime


class HistoryResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[HistoryItem]
