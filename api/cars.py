from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.session import get_db
from schemas.car import CarCreate, CarResponse, CarStatusEnum, CarUpdate
from services.car_service import CarService


router = APIRouter()


def get_car_service(db: Session = Depends(get_db)) -> CarService:
    return CarService(db=db)


@router.post(
    "",
    response_model=CarResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_car(car: CarCreate, service: CarService = Depends(get_car_service)) -> CarResponse:
    return service.add_car(car)


@router.get(
    "",
    response_model=List[CarResponse],
)
def list_cars(
    status_filter: Optional[CarStatusEnum] = None,
    service: CarService = Depends(get_car_service),
) -> List[CarResponse]:
    return service.list_cars(status_filter=status_filter)


@router.put(
    "/{car_id}",
    response_model=CarResponse,
)
def update_car(
    car_id: int,
    car_update: CarUpdate,
    service: CarService = Depends(get_car_service),
) -> CarResponse:
    try:
        updated = service.update_car(car_id=car_id, car_update=car_update)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    return updated


@router.delete(
    "/{car_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_car(car_id: int, service: CarService = Depends(get_car_service)) -> None:
    deleted = service.delete_car(car_id=car_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")

