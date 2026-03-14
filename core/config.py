from functools import lru_cache
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application configuration."""

    app_name: str = "Rental System"
    environment: str = Field("local", env="ENVIRONMENT")

    database_url: str = Field(
        "postgresql+psycopg2://postgres:postgres@rental-system-db:5432/vehicledb",
        env="DATABASE_URL",
    )

    rabbitmq_url: str = Field(
        "amqp://guest:guest@localhost:5672/",
        env="RABBITMQ_URL",
    )
    rabbitmq_exchange: str = Field(
        "rental_events",
        env="RABBITMQ_EXCHANGE",
    )

    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_file: str = Field("rental_system.log", env="LOG_FILE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()

