import logging
from typing import List, Optional

from sqlalchemy.orm import Session

from models import CarStatus
from repositories.car_repository import CarRepository
from repositories.rental_repository import RentalRepository
from schemas.car import CarCreate, CarResponse, CarStatusEnum, CarUpdate


logger = logging.getLogger(__name__)


class CarService:
    """
    Business logic for car management.

    Request → API → Service → Repository → Database.
    """

    def __init__(self, db: Session) -> None:
        self.db = db
        self.cars = CarRepository(db)
        self.rentals = RentalRepository(db)

    def add_car(self, car: CarCreate) -> CarResponse:
        db_car = self.cars.create(
            model=car.model,
            year=car.year,
            status=self._to_model_status(car.status),
        )
        logger.info("Car added | car_id=%s model=%s year=%s", db_car.car_id, db_car.model, db_car.year)
        return CarResponse.from_orm(db_car)

    def list_cars(self, status_filter: Optional[CarStatusEnum]) -> List[CarResponse]:
        model_status = self._to_model_status(status_filter) if status_filter else None
        cars = self.cars.list(status_filter=model_status)
        return [CarResponse.from_orm(c) for c in cars]

    def update_car(self, car_id: int, car_update: CarUpdate) -> Optional[CarResponse]:
        car = self.cars.get(car_id)
        if not car:
            logger.warning("Update car failed | car_id=%s not found", car_id)
            return None

        if car_update.model is not None:
            car.model = car_update.model
        if car_update.year is not None:
            car.year = car_update.year
        if car_update.status is not None:
            new_status = self._to_model_status(car_update.status)

            active_rental = self.rentals.get_active_for_car(car_id)

            # Prevent inconsistent states between car status and rentals.
            if active_rental and new_status != CarStatus.IN_USE:
                logger.warning(
                    "Update car status rejected | car_id=%s has active rental_id=%s requested_status=%s",
                    car_id,
                    active_rental.rental_id,
                    new_status.value,
                )
                raise ValueError("Cannot change car status while it has an active rental")

            if not active_rental and new_status == CarStatus.IN_USE:
                logger.warning(
                    "Update car status rejected | car_id=%s no active rental requested_status=%s",
                    car_id,
                    new_status.value,
                )
                raise ValueError("Cannot set car status to in_use without an active rental")

            car.status = new_status

        car = self.cars.save(car)
        logger.info("Car updated | car_id=%s", car.car_id)
        return CarResponse.from_orm(car)

    def delete_car(self, car_id: int) -> bool:
        deleted = self.cars.delete(car_id)
        if deleted:
            logger.info("Car deleted | car_id=%s", car_id)
        else:
            logger.warning("Delete car failed | car_id=%s not found", car_id)
        return deleted

    @staticmethod
    def _to_model_status(status: CarStatusEnum | None) -> CarStatus:
        if status is None:
            return CarStatus.AVAILABLE
        mapping = {
            CarStatusEnum.available: CarStatus.AVAILABLE,
            CarStatusEnum.in_use: CarStatus.IN_USE,
            CarStatusEnum.under_maintenance: CarStatus.UNDER_MAINTENANCE,
        }
        return mapping[status]

