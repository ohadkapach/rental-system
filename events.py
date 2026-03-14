from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass
class RentalCreated:
    rental_id: int
    car_id: int
    customer_name: str
    start_date: date


@dataclass
class RentalEnded:
    rental_id: int
    car_id: int
    end_date: date


class RentalEventPublisher(Protocol):
    """
    Abstraction for publishing rental-related events.

    A real implementation could send messages to Kafka, RabbitMQ, etc.
    """

    def publish_rental_created(self, event: RentalCreated) -> None:  # pragma: no cover - interface only
        ...

    def publish_rental_ended(self, event: RentalEnded) -> None:  # pragma: no cover - interface only
        ...


class NoOpRentalEventPublisher:
    """
    Default implementation used in this assignment.

    It keeps the code simple while providing a clear extension point
    for future message queue integration.
    """

    def publish_rental_created(self, event: RentalCreated) -> None:
        return None

    def publish_rental_ended(self, event: RentalEnded) -> None:
        return None

