from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import api_router
from core.config import get_settings
from core.logging_config import configure_logging
from db.init_db import init_db
from db.session import engine
from metrics import metrics_router, metrics_middleware


def create_app() -> FastAPI:
    """Application factory."""
    configure_logging()
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Rental System for a Car Rental Company",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.middleware("http")(metrics_middleware)

    app.include_router(api_router)
    app.include_router(metrics_router)

    @app.on_event("startup")
    def on_startup() -> None:
        init_db(engine)

    return app


app = create_app()

