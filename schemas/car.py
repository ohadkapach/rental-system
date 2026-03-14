from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class CarStatusEnum(str, Enum):
    available = "available"
    in_use = "in_use"
    under_maintenance = "under_maintenance"


class CarBase(BaseModel):
    model: str = Field(..., max_length=100)
    year: int = Field(..., ge=1900)
    status: CarStatusEnum = Field(default=CarStatusEnum.available)


class CarCreate(CarBase):
    pass


class CarUpdate(BaseModel):
    model: Optional[str] = Field(default=None, max_length=100)
    year: Optional[int] = Field(default=None, ge=1900)
    status: Optional[CarStatusEnum] = None


class CarResponse(CarBase):
    car_id: int

    class Config:
        orm_mode = True

