"""
Nightly rollup job. Reads the day's raw predictions + recommendation
snapshots (forecasts rows with a non-null recommended_departure) and writes
one summarized row per (user, commute) into `analytics` — the table
GET /analytics reads from. Re-running for the same date is safe: existing
rows for that date are replaced rather than duplicated.
"""
import logging
from collections import defaultdict
from datetime import date, datetime, timedelta

from app.db.database import SessionLocal
from app.db.models import Analytics, Commute, Forecast, Prediction

logger = logging.getLogger("commuteai.analytics_aggregator")


def _day_bounds(target_date: date):
    start = datetime.combine(target_date, datetime.min.time())
    end = start + timedelta(days=1)
    return start, end


def aggregate_day(target_date: date | None = None) -> int:
    target_date = target_date or (date.today() - timedelta(days=1))
    start, end = _day_bounds(target_date)
    db = SessionLocal()
    written = 0
    try:
        predictions = (
            db.query(Prediction)
            .filter(Prediction.user_id.isnot(None), Prediction.created_at >= start, Prediction.created_at < end)
            .all()
        )
        forecasts = (
            db.query(Forecast)
            .filter(
                Forecast.user_id.isnot(None), Forecast.recommended_departure.isnot(None),
                Forecast.created_at >= start, Forecast.created_at < end,
            )
            .all()
        )

        pred_groups = defaultdict(list)
        for p in predictions:
            pred_groups[(p.user_id, p.commute_id)].append(p)

        fc_groups = defaultdict(list)
        for f in forecasts:
            fc_groups[(f.user_id, f.commute_id)].append(f)

        keys = set(pred_groups) | set(fc_groups)
        if not keys:
            logger.info("No activity on %s, nothing to aggregate", target_date)
            return 0

        # idempotent re-run: clear existing rollups for this date/keys first
        for user_id, commute_id in keys:
            db.query(Analytics).filter(
                Analytics.user_id == user_id, Analytics.commute_id == commute_id, Analytics.period_date == target_date
            ).delete()

        for user_id, commute_id in keys:
            preds = pred_groups.get((user_id, commute_id), [])
            fcs = fc_groups.get((user_id, commute_id), [])

            trips_count = len(preds) or len(fcs)
            avg_duration_min = round(sum(p.predicted_duration_min for p in preds) / len(preds), 1) if preds else None
            avg_optimized_duration_min = (
                round(sum(f.recommended_duration_min for f in fcs) / len(fcs), 1) if fcs else None
            )
            minutes_saved = round(sum(f.time_saved_min or 0 for f in fcs), 1) if fcs else 0.0

            on_time_samples = [
                1 if abs((p.actual_duration_min - p.predicted_duration_min)) <= 5 else 0
                for p in preds if p.actual_duration_min is not None
            ]
            on_time_rate = round(sum(on_time_samples) / len(on_time_samples), 3) if on_time_samples else None

            dominant_mode = None
            if commute_id is not None:
                commute = db.query(Commute).filter(Commute.id == commute_id).first()
                dominant_mode = commute.transport_mode if commute else None

            db.add(Analytics(
                user_id=user_id, commute_id=commute_id, period_date=target_date,
                trips_count=trips_count, avg_duration_min=avg_duration_min,
                avg_optimized_duration_min=avg_optimized_duration_min, minutes_saved=minutes_saved,
                on_time_rate=on_time_rate, dominant_mode=dominant_mode,
            ))
            written += 1

        db.commit()
        logger.info("Aggregated %d analytics rows for %s", written, target_date)
    finally:
        db.close()
    return written


if __name__ == "__main__":
    # Convenience: `python -m app.jobs.analytics_aggregator` aggregates today
    # (not just yesterday) so you can see results immediately in local dev.
    logging.basicConfig(level=logging.INFO)
    aggregate_day(date.today())
