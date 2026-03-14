from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.session import get_db
from rabbitmq_events import RabbitMQRentalEventPublisher
from schemas.rental import RentalCreate, RentalEndRequest, RentalResponse
from services.rental_service import RentalService


router = APIRouter()


def get_rental_service(db: Session = Depends(get_db)) -> RentalService:
    return RentalService(
        db=db,
        event_publisher=RabbitMQRentalEventPublisher(),
    )


@router.post(
    "",
    response_model=RentalResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_rental(
    rental: RentalCreate,
    service: RentalService = Depends(get_rental_service),
) -> RentalResponse:
    try:
        return service.start_rental(rental)
    except ValueError as exc:
        # Business rule violations (e.g., car not available / already rented)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post(
    "/{rental_id}/end",
    response_model=RentalResponse,
)
def end_rental(
    rental_id: int,
    body: RentalEndRequest,
    service: RentalService = Depends(get_rental_service),
) -> RentalResponse:
    ended = service.end_rental(rental_id=rental_id, end_date=body.end_date)
    if not ended:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active rental not found",
        )
    return ended

