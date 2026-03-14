from datetime import date
from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Rental


class RentalRepository:
    """Data access for rentals."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, car_id: int, customer_name: str, start_date: date) -> Rental:
        rental = Rental(car_id=car_id, customer_name=customer_name, start_date=start_date)
        self.db.add(rental)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            # Likely violated the "one active rental per car" constraint.
            raise ValueError("Car already has an active rental")
        self.db.refresh(rental)
        return rental

    def get(self, rental_id: int) -> Optional[Rental]:
        return self.db.get(Rental, rental_id)

    def get_active_for_car(self, car_id: int) -> Optional[Rental]:
        stmt = select(Rental).where(
            and_(Rental.car_id == car_id, Rental.end_date.is_(None)),
        )
        return self.db.execute(stmt).scalars().first()

    def save(self, rental: Rental) -> Rental:
        self.db.add(rental)
        self.db.commit()
        self.db.refresh(rental)
        return rental

