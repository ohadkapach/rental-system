import json
import logging
from typing import Any, Dict

import pika

from core.config import get_settings
from events import RentalCreated, RentalEnded, RentalEventPublisher


logger = logging.getLogger(__name__)


class RabbitMQRentalEventPublisher(RentalEventPublisher):
    """
    RabbitMQ implementation of RentalEventPublisher.

    Publishes JSON messages for rental lifecycle events.
    """

    def __init__(self) -> None:
        settings = get_settings()
        self._url = settings.rabbitmq_url
        self._exchange = settings.rabbitmq_exchange
        self._exchange_type = "topic"

    def _publish(self, routing_key: str, payload: Dict[str, Any]) -> None:
        try:
            params = pika.URLParameters(self._url)
            connection = pika.BlockingConnection(params)
            channel = connection.channel()

            channel.exchange_declare(
                exchange=self._exchange,
                exchange_type=self._exchange_type,
                durable=True,
            )

            body = json.dumps(payload).encode("utf-8")

            channel.basic_publish(
                exchange=self._exchange,
                routing_key=routing_key,
                body=body,
                properties=pika.BasicProperties(
                    content_type="application/json",
                    delivery_mode=2,  # persistent
                ),
            )

            connection.close()
        except Exception:
            logger.exception("Failed to publish rental event to RabbitMQ")

    def publish_rental_created(self, event: RentalCreated) -> None:
        self._publish(
            "rental.created",
            {
                "event_type": "rental_created",
                "rental_id": event.rental_id,
                "car_id": event.car_id,
                "customer_name": event.customer_name,
                "start_date": event.start_date.isoformat(),
            },
        )

    def publish_rental_ended(self, event: RentalEnded) -> None:
        self._publish(
            "rental.ended",
            {
                "event_type": "rental_ended",
                "rental_id": event.rental_id,
                "car_id": event.car_id,
                "end_date": event.end_date.isoformat(),
            },
        )

