from collections import Counter
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import Analytics, User
from app.schemas.analytics import AnalyticsResponse, DailyPoint, ModeShare

router = APIRouter(tags=["analytics"])


@router.get("/analytics", response_model=AnalyticsResponse)
def analytics(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    range_end = date.today()
    range_start = range_end - timedelta(days=days)

    rows = (
        db.query(Analytics)
        .filter(Analytics.user_id == current_user.id, Analytics.period_date >= range_start, Analytics.period_date <= range_end)
        .order_by(Analytics.period_date.asc())
        .all()
    )

    if not rows:
        return AnalyticsResponse(
            range_start=range_start, range_end=range_end, total_trips=0, total_minutes_saved=0.0,
            avg_daily_commute_min=None, on_time_rate=None, daily=[], mode_breakdown=[],
            note=(
                "No aggregated analytics yet for this period. Rows are written here by the nightly "
                "analytics_aggregator job once you have logged predictions or recommendations — try "
                "/predict or /recommendation a few times, then re-check tomorrow."
            ),
        )

    total_trips = sum(r.trips_count for r in rows)
    total_minutes_saved = round(sum(r.minutes_saved for r in rows), 1)

    weighted_durations = [(r.avg_duration_min, r.trips_count) for r in rows if r.avg_duration_min is not None]
    avg_daily_commute_min = (
        round(sum(d * c for d, c in weighted_durations) / sum(c for _, c in weighted_durations), 1)
        if weighted_durations else None
    )

    weighted_otr = [(r.on_time_rate, r.trips_count) for r in rows if r.on_time_rate is not None]
    on_time_rate = (
        round(sum(o * c for o, c in weighted_otr) / sum(c for _, c in weighted_otr), 3)
        if weighted_otr else None
    )

    mode_counts = Counter(r.dominant_mode.value for r in rows if r.dominant_mode is not None)
    mode_breakdown = [
        ModeShare(transport_mode=mode, trip_count=count, share_pct=round(100 * count / sum(mode_counts.values()), 1))
        for mode, count in mode_counts.most_common()
    ]

    daily = [
        DailyPoint(
            period_date=r.period_date, trips_count=r.trips_count, avg_duration_min=r.avg_duration_min,
            avg_optimized_duration_min=r.avg_optimized_duration_min, minutes_saved=r.minutes_saved,
            on_time_rate=r.on_time_rate, dominant_mode=r.dominant_mode.value if r.dominant_mode else None,
        )
        for r in rows
    ]

    return AnalyticsResponse(
        range_start=range_start, range_end=range_end, total_trips=total_trips,
        total_minutes_saved=total_minutes_saved, avg_daily_commute_min=avg_daily_commute_min,
        on_time_rate=on_time_rate, daily=daily, mode_breakdown=mode_breakdown,
    )
