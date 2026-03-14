from datetime import date

from pydantic import BaseModel, Field


class RentalCreate(BaseModel):
    car_id: int
    customer_name: str = Field(..., max_length=100)
    start_date: date


class RentalEndRequest(BaseModel):
    end_date: date


class RentalResponse(BaseModel):
    rental_id: int
    car_id: int
    customer_name: str
    start_date: date
    end_date: date | None

    class Config:
        orm_mode = True

