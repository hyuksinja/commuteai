from datetime import date

from pydantic import BaseModel

from app.schemas.common import TransportModeEnum


class DailyPoint(BaseModel):
    period_date: date
    trips_count: int
    avg_duration_min: float | None
    avg_optimized_duration_min: float | None
    minutes_saved: float
    on_time_rate: float | None
    dominant_mode: TransportModeEnum | None


class ModeShare(BaseModel):
    transport_mode: TransportModeEnum
    trip_count: int
    share_pct: float


class AnalyticsResponse(BaseModel):
    range_start: date
    range_end: date
    total_trips: int
    total_minutes_saved: float
    avg_daily_commute_min: float | None
    on_time_rate: float | None
    daily: list[DailyPoint]
    mode_breakdown: list[ModeShare]
    note: str | None = None  # populated e.g. when no aggregated data exists yet
