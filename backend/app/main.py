import logging
from contextlib import asynccontextmanager
from datetime import date

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analytics, assistant, auth, commute, forecast, history, predict, recommendation, route, users
from app.core.config import settings
from app.jobs.analytics_aggregator import aggregate_day
from app.jobs.traffic_collector import collect_traffic_snapshot

logging.basicConfig(level=logging.INFO if not settings.DEBUG else logging.DEBUG)
logger = logging.getLogger("commuteai")

scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.ENABLE_BACKGROUND_JOBS:
        scheduler.add_job(
            collect_traffic_snapshot, "interval",
            minutes=settings.TRAFFIC_COLLECTION_INTERVAL_MINUTES,
            id="traffic_collector", replace_existing=True,
        )
        scheduler.add_job(
            lambda: aggregate_day(date.today()), CronTrigger(hour=0, minute=10),
            id="analytics_aggregator", replace_existing=True,
        )
        scheduler.start()
        logger.info(
            "Background jobs started: traffic_collector every %d min, analytics_aggregator daily at 00:10",
            settings.TRAFFIC_COLLECTION_INTERVAL_MINUTES,
        )
    yield
    if settings.ENABLE_BACKGROUND_JOBS:
        scheduler.shutdown(wait=False)


app = FastAPI(
    title=settings.APP_NAME,
    description="Traffic prediction & departure-time recommendation API for Bengaluru commuters.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(users.router, prefix=settings.API_V1_PREFIX)
app.include_router(predict.router, prefix=settings.API_V1_PREFIX)
app.include_router(route.router, prefix=settings.API_V1_PREFIX)
app.include_router(forecast.router, prefix=settings.API_V1_PREFIX)
app.include_router(commute.router, prefix=settings.API_V1_PREFIX)
app.include_router(recommendation.router, prefix=settings.API_V1_PREFIX)
app.include_router(analytics.router, prefix=settings.API_V1_PREFIX)
app.include_router(history.router, prefix=settings.API_V1_PREFIX)
app.include_router(assistant.router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "env": settings.ENV}
