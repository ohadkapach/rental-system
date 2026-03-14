from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Car, CarStatus


class CarRepository:
    """Data access for cars."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, model: str, year: int, status: CarStatus) -> Car:
        car = Car(model=model, year=year, status=status)
        self.db.add(car)
        self.db.commit()
        self.db.refresh(car)
        return car

    def get(self, car_id: int) -> Optional[Car]:
        return self.db.get(Car, car_id)

    def list(self, status_filter: Optional[CarStatus] = None) -> List[Car]:
        stmt = select(Car)
        if status_filter is not None:
            stmt = stmt.where(Car.status == status_filter)
        return list(self.db.execute(stmt).scalars().all())

    def delete(self, car_id: int) -> bool:
        car = self.get(car_id)
        if not car:
            return False
        self.db.delete(car)
        self.db.commit()
        return True

    def save(self, car: Car) -> Car:
        self.db.add(car)
        self.db.commit()
        self.db.refresh(car)
        return car

