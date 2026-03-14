import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Integer, String

from .base import Base


class CarStatus(str, enum.Enum):
    AVAILABLE = "available"
    IN_USE = "in_use"
    UNDER_MAINTENANCE = "under_maintenance"


class Car(Base):
    __tablename__ = "cars"

    car_id = Column(Integer, primary_key=True, index=True)
    model = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    status = Column(
        Enum(CarStatus, name="car_status_enum", native_enum=False),
        nullable=False,
        default=CarStatus.AVAILABLE,
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

