# Notification Service

The Notifications module provides multi-channel message delivery to platform users. It is an infrastructure service that consumes domain events from all business modules of the platform (student management, scheduling, LMS, finance, document management, analytics) and transforms them into personalized notifications through the following channels: email (SMTP), SMS (gateway), push notifications (FCM/APNS), and in-app notifications (WebSocket / SSE).

The module is part of the platform’s end-to-end communication infrastructure and implements the Event-Driven Notifications pattern with guaranteed delivery via Apache Kafka.

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy (async) + asyncpg
- Alembic
- Kafka (Confluent)
- Dependency Injector
- Poetry
- Docker Compose

## Features

- Notification CRUD-oriented operations for users
- Unread notifications counter
- Mark a single notification or all user notifications as read
- Kafka consumer integration for incoming notification events
- Database migrations via Alembic

## Project Structure

```text
src/app/
  main.py                 # FastAPI app factory and lifespan
  router/                 # HTTP routes
  service/                # Business logic
  repository/             # Data access layer
  core/                   # DI container, config, DB, Kafka
  schema/                 # Pydantic schemas
migrations/               # Alembic migration scripts
tests/                    # Test suite
docker-compose.yml        # Local infrastructure and app services
```

## Prerequisites

- Python 3.11
- Poetry
- Docker + Docker Compose (recommended for full local environment)

## Environment Variables

1. Copy sample config:

```bash
cp env.sample .env
```

2. Adjust values if needed.

Main variables:

- `APP_DB_HOST`
- `APP_DB_PORT`
- `APP_DB_NAME`
- `APP_DB_USER`
- `APP_DB_PASSWORD`
- `APP_KAFKA_BROKER`
- `APP_KAFKA_NOTIFICATION_TOPIC`
- `APP_KAFKA_NOTIFICATION_PRODUCER_TOPIC`

## Run with Docker Compose (recommended)

Starts PostgreSQL, Kafka, Zookeeper, migrations, and the app:

```bash
docker compose up --build
```

Service endpoints:

- App: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- Kafdrop: `http://localhost:9100`

## Run Locally (without Docker for app process)

1. Install dependencies:

```bash
poetry install
```

2. Ensure PostgreSQL and Kafka are available (for example, via Docker Compose).

3. Run migrations:

```bash
poetry run alembic upgrade head
```

4. Start the app:

```bash
poetry run app
```

The service will be available at `http://localhost:8000`.


## Testing

Run tests with:

```bash
poetry run pytest
```

## Migrations

Create a migration:

```bash
poetry run alembic revision --autogenerate -m "your message"
```

Apply migrations:

```bash
poetry run alembic upgrade head
```
