from fastapi import APIRouter

from .cars import router as cars_router
from .rentals import router as rentals_router


api_router = APIRouter(prefix="/api")
api_router.include_router(cars_router, prefix="/cars", tags=["cars"])
api_router.include_router(rentals_router, prefix="/rentals", tags=["rentals"])

