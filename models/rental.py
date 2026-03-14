from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Index
from sqlalchemy.orm import relationship

from .base import Base
from .car import Car


class Rental(Base):
    __tablename__ = "rentals"
    __table_args__ = (
        # Ensure at most one active (end_date is NULL) rental per car_id.
        Index(
            "ix_rentals_active_car",
            "car_id",
            unique=True,
            postgresql_where=(  # type: ignore[arg-type]
                Column("end_date", Date).is_(None)
            ),
        ),
    )

    rental_id = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.car_id", ondelete="CASCADE"), nullable=False)
    customer_name = Column(String(100), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    car = relationship(Car, backref="rentals")

