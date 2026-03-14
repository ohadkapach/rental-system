## Rental System

Python FastAPI service for managing a small fleet of cars and rentals for a car rental company.

### Architecture

- **API layer (`api/`)**: FastAPI routers, request/response validation, delegates to services.
- **Service layer (`services/`)**: Business logic (car status rules, rental rules).
- **Repository layer (`repositories/`)**: SQLAlchemy ORM data access.
- **Database layer (`db/`, `models/`)**: PostgreSQL via SQLAlchemy models and engine/session.
- **Metrics (`metrics/`)**: Prometheus metrics and request duration middleware.
- **Core (`core/`)**: Settings and structured logging configuration.

Request flow:

`HTTP request → FastAPI endpoint (api) → Service → Repository → PostgreSQL`

High‑level flow diagram:

```text
Client
  |
  v
FastAPI Router (api/)
  |
  v
Service (services/)
  |
  v
Repository (repositories/)
  |
  v
SQLAlchemy Models (models/) -> PostgreSQL (db)
```

### Database choice

- **Database**: PostgreSQL (relational, widely used in production, strong SQL support).
- **ORM**: SQLAlchemy, which provides a clear mapping between Python classes and tables and keeps the data access layer explicit and testable.
- This combination is common in real-world Python backends, easy to containerize, and simple to switch to another relational database later if needed.

### Project Structure

```text
rental-system/
  api/
    __init__.py        # API router, includes cars and rentals
    cars.py            # Car endpoints
    rentals.py         # Rental endpoints
  core/
    config.py          # Settings (DATABASE_URL, logging, etc.)
    logging_config.py  # Console + file logging configuration
  db/
    session.py         # SQLAlchemy engine and session
    init_db.py         # create_all on startup
  metrics/
    __init__.py        # /metrics endpoint and middleware
  models/
    base.py            # SQLAlchemy Base
    car.py             # Car model + CarStatus enum
    rental.py          # Rental model
    __init__.py
  repositories/
    car_repository.py      # Car DB operations
    rental_repository.py   # Rental DB operations
  schemas/
    car.py             # Pydantic models for cars
    rental.py          # Pydantic models for rentals
  services/
    car_service.py     # Car business logic
    rental_service.py  # Rental business logic
  tests/
    test_services.py   # pytest unit tests
    __init__.py
  core/__init__.py
  db/__init__.py
  main.py              # FastAPI app factory
  requirements.txt
  Dockerfile
  docker-compose.yml
  README.md
```

### Running the Project

#### 1. With Docker Compose (recommended)

From the project root:

```bash
docker-compose up --build
```

This will start:

- **PostgreSQL** on port `5432`
- **RabbitMQ** on ports `5672` (AMQP) and `15672` (management UI)
- **FastAPI service** on port `8000`

The app will auto‑create tables on startup.

#### 2. Local (without Docker)

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Ensure a PostgreSQL instance is running and set `DATABASE_URL` env var if different from the default.
4. Run the app:

```bash
uvicorn main:app --reload
```

### API Documentation

Once the service is running, open:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### REST API Overview

Base prefix for business endpoints: `/api`.

- **Cars**
  - **POST** `/api/cars` – add a new car.
  - **GET** `/api/cars` – list cars (optional `status_filter` query).
  - **PUT** `/api/cars/{car_id}` – update car details or status.
  - **DELETE** `/api/cars/{car_id}` – delete a car.

- **Rentals**
  - **POST** `/api/rentals` – register a new rental.
  - **POST** `/api/rentals/{rental_id}/end` – end a rental.

- **Metrics**
  - **GET** `/metrics` – Prometheus metrics endpoint.

### Example Requests

Create a car:

```bash
curl -X POST "http://localhost:8000/api/cars" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Toyota Corolla",
    "year": 2020,
    "status": "available"
  }'
```

List all available cars:

```bash
curl "http://localhost:8000/api/cars?status_filter=available"
```

Update a car status to `under_maintenance`:

```bash
curl -X PUT "http://localhost:8000/api/cars/1" \
  -H "Content-Type: application/json" \
  -d '{"status": "under_maintenance"}'
```

Start a rental:

```bash
curl -X POST "http://localhost:8000/api/rentals" \
  -H "Content-Type: application/json" \
  -d '{
    "car_id": 1,
    "customer_name": "Alice",
    "start_date": "2026-03-14"
  }'
```

End a rental:

```bash
curl -X POST "http://localhost:8000/api/rentals/1/end" \
  -H "Content-Type: application/json" \
  -d '{"end_date": "2026-03-15"}'
```

### Logging

Logging is configured via the built‑in `logging` module:

- Console logs.
- Rotating file logs (`rental_system.log` by default).

Examples of structured log messages:

- `Car added | car_id=1 model=Toyota Corolla year=2020`
- `Rental started | rental_id=5 car_id=1 customer=Alice`
- `Rental ended | rental_id=5 car_id=1 end_date=2026-03-15`

### Metrics

Prometheus metrics (via `prometheus_client`):

- **Request latency histogram**:
  - `http_request_duration_seconds{method, path}` – can be used to calculate average response times per endpoint.
- **Number of active cars**:
  - `active_cars_total` – counts cars whose status is `available`.
- **Number of ongoing rentals**:
  - `ongoing_rentals_total` – counts rentals where `end_date` is `NULL` (not yet ended).

Request duration is measured by lightweight middleware in `metrics/__init__.py`, which wraps every HTTP request.

### Tests

Tests use **pytest** and an in‑memory SQLite database (only for tests) with the same SQLAlchemy models.

Run tests:

```bash
pytest
```

Included examples:

- Adding a car.
- Renting an available car.
- Preventing rental of an unavailable car.
- Ending a rental updates the car status back to `available`.

### RabbitMQ Event Publishing

The service publishes rental lifecycle events to **RabbitMQ** whenever a rental is started or ended.

- **Event definitions** live in `events.py`:
  - `RentalCreated`
  - `RentalEnded`
- **Publisher interface**: `RentalEventPublisher` (a `Protocol`).
- **RabbitMQ implementation**: `RabbitMQRentalEventPublisher` in `rabbitmq_events.py`.

#### Configuration

RabbitMQ settings are configured via environment variables (with sensible defaults):

- `RABBITMQ_URL` – connection URL (default: `amqp://guest:guest@localhost:5672/`)
- `RABBITMQ_EXCHANGE` – exchange name for events (default: `rental_events`)

These are exposed in `core/config.py` as:

- `Settings.rabbitmq_url`
- `Settings.rabbitmq_exchange`

When using Docker Compose, the defaults are already wired:

- `RABBITMQ_URL=amqp://guest:guest@rental-system-rabbitmq:5672/`
- `RABBITMQ_EXCHANGE=rental_events`

#### Wiring

The `RentalService` accepts an `event_publisher` implementing `RentalEventPublisher`.  
The `api/rentals.py` dependency wires the RabbitMQ publisher into the service:

- `POST /api/rentals` (start rental)
- `POST /api/rentals/{rental_id}/end` (end rental)

Whenever a rental starts or ends, the service calls:

- `publish_rental_created` with a JSON payload (e.g. `rental_id`, `car_id`, `customer_name`, `start_date`)
- `publish_rental_ended` with a JSON payload (e.g. `rental_id`, `car_id`, `end_date`)

Messages are published as **JSON** to the configured RabbitMQ exchange using routing keys:

- `rental.created`
- `rental.ended`

If RabbitMQ is unavailable, the publisher **logs an error** but does not crash the HTTP request.

