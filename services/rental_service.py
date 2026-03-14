import logging
from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from events import (
    NoOpRentalEventPublisher,
    RentalCreated,
    RentalEnded,
    RentalEventPublisher,
)
from models import CarStatus
from repositories.car_repository import CarRepository
from repositories.rental_repository import RentalRepository
from schemas.rental import RentalCreate, RentalResponse


logger = logging.getLogger(__name__)


class RentalService:
    """
    Business logic for rentals.

    All business rules live here, not in the API layer.
    """

    def __init__(
        self,
        db: Session,
        event_publisher: RentalEventPublisher | None = None,
    ) -> None:
        self.db = db
        self.cars = CarRepository(db)
        self.rentals = RentalRepository(db)
        self.events: RentalEventPublisher = event_publisher or NoOpRentalEventPublisher()

    def start_rental(self, rental: RentalCreate) -> RentalResponse:
        car = self.cars.get(rental.car_id)
        if not car:
            logger.warning("Rental start failed | car_id=%s not found", rental.car_id)
            raise ValueError("Car does not exist")

        if car.status != CarStatus.AVAILABLE:
            logger.warning(
                "Rental start failed | car_id=%s status=%s",
                rental.car_id,
                car.status.value,
            )
            raise ValueError("Car is not available for rental")

        active_rental = self.rentals.get_active_for_car(rental.car_id)
        if active_rental:
            logger.warning(
                "Rental start failed | car_id=%s already has active rental",
                rental.car_id,
            )
            raise ValueError("Car already has an active rental")

        db_rental = self.rentals.create(
            car_id=rental.car_id,
            customer_name=rental.customer_name,
            start_date=rental.start_date,
        )

        car.status = CarStatus.IN_USE
        self.cars.save(car)

        logger.info(
            "Rental started | rental_id=%s car_id=%s customer=%s",
            db_rental.rental_id,
            db_rental.car_id,
            db_rental.customer_name,
        )
        self.events.publish_rental_created(
            RentalCreated(
                rental_id=db_rental.rental_id,
                car_id=db_rental.car_id,
                customer_name=db_rental.customer_name,
                start_date=db_rental.start_date,
            ),
        )
        return RentalResponse.from_orm(db_rental)

    def end_rental(self, rental_id: int, end_date: date) -> Optional[RentalResponse]:
        rental = self.rentals.get(rental_id)
        if not rental or rental.end_date is not None:
            logger.warning("End rental failed | rental_id=%s not active", rental_id)
            return None

        rental.end_date = end_date
        rental = self.rentals.save(rental)

        car = self.cars.get(rental.car_id)
        if car:
            car.status = CarStatus.AVAILABLE
            self.cars.save(car)

        logger.info(
            "Rental ended | rental_id=%s car_id=%s end_date=%s",
            rental.rental_id,
            rental.car_id,
            rental.end_date,
        )
        self.events.publish_rental_ended(
            RentalEnded(
                rental_id=rental.rental_id,
                car_id=rental.car_id,
                end_date=rental.end_date,
            ),
        )
        return RentalResponse.from_orm(rental)

