from time import time
from typing import Callable

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Gauge, Histogram, generate_latest
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from db.session import get_db
from models import Car, CarStatus, Rental


REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "path"],
)

ACTIVE_CARS_GAUGE = Gauge(
    "active_cars_total",
    "Number of cars with status=available",
)

ONGOING_RENTALS_GAUGE = Gauge(
    "ongoing_rentals_total",
    "Number of rentals with no end_date",
)


async def metrics_middleware(request, call_next: Callable):
    """Middleware measuring request duration."""
    start = time()
    response = await call_next(request)
    duration = time() - start
    REQUEST_LATENCY.labels(
        method=request.method,
        path=request.url.path,
    ).observe(duration)
    return response


metrics_router = APIRouter()


def _update_gauges(db: Session) -> None:
    active_cars = db.execute(
        select(func.count()).select_from(Car).where(Car.status == CarStatus.AVAILABLE),
    ).scalar_one()
    ongoing_rentals = db.execute(
        select(func.count())
        .select_from(Rental)
        .where(and_(Rental.end_date.is_(None))),
    ).scalar_one()

    ACTIVE_CARS_GAUGE.set(active_cars)
    ONGOING_RENTALS_GAUGE.set(ongoing_rentals)


@metrics_router.get("/metrics")
def metrics(db: Session = Depends(get_db)) -> PlainTextResponse:
    _update_gauges(db)
    data = generate_latest()
    return PlainTextResponse(data.decode("utf-8"), media_type=CONTENT_TYPE_LATEST)

