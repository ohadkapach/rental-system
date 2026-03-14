from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from models import Base, CarStatus, Car
from schemas.car import CarCreate, CarStatusEnum
from schemas.rental import RentalCreate
from services.car_service import CarService
from services.rental_service import RentalService


def create_test_session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, class_=Session)
    Base.metadata.create_all(bind=engine)
    return TestingSessionLocal()


def test_add_car() -> None:
    db = create_test_session()
    service = CarService(db=db)

    car = service.add_car(CarCreate(model="Toyota Corolla", year=2020, status=CarStatusEnum.available))

    assert car.car_id is not None
    assert car.model == "Toyota Corolla"
    assert car.status == CarStatusEnum.available


def test_rent_available_car() -> None:
    db = create_test_session()
    car_service = CarService(db=db)
    rental_service = RentalService(db=db)

    car = car_service.add_car(CarCreate(model="Honda Civic", year=2021, status=CarStatusEnum.available))

    rental = rental_service.start_rental(
        RentalCreate(car_id=car.car_id, customer_name="Alice", start_date=date.today()),
    )

    assert rental.rental_id is not None
    db_car = db.get(Car, car.car_id)
    assert db_car is not None
    assert db_car.status == CarStatus.IN_USE


def test_prevent_rental_of_unavailable_car() -> None:
    db = create_test_session()
    car_service = CarService(db=db)
    rental_service = RentalService(db=db)

    car = car_service.add_car(CarCreate(model="Ford Focus", year=2019, status=CarStatusEnum.in_use))

    try:
        rental_service.start_rental(
            RentalCreate(car_id=car.car_id, customer_name="Bob", start_date=date.today()),
        )
        raised = False
    except ValueError:
        raised = True

    assert raised is True


def test_end_rental_updates_car_status() -> None:
    db = create_test_session()
    car_service = CarService(db=db)
    rental_service = RentalService(db=db)

    car = car_service.add_car(CarCreate(model="Tesla Model 3", year=2022, status=CarStatusEnum.available))

    rental = rental_service.start_rental(
        RentalCreate(car_id=car.car_id, customer_name="Carol", start_date=date.today()),
    )

    ended = rental_service.end_rental(rental_id=rental.rental_id, end_date=date.today())
    db_car = db.get(Car, car.car_id)
    assert ended is not None
    assert db_car is not None
    assert db_car.status == CarStatus.AVAILABLE

