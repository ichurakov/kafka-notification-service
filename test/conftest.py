from unittest.mock import AsyncMock

import pytest
import pytest_asyncio
from testcontainers.postgres import PostgresContainer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.container import Container
from app.model.base import Base


@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer("postgres:16") as postgres:
        yield postgres


@pytest_asyncio.fixture
async def db_engine(postgres_container):
    sync_url = postgres_container.get_connection_url()
    async_url = sync_url.replace("postgresql+psycopg2://", "postgresql+asyncpg://", 1)

    engine = create_async_engine(async_url, echo=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    try:
        yield engine
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()


@pytest_asyncio.fixture
async def session_factory(db_engine):
    yield async_sessionmaker(
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )


@pytest_asyncio.fixture
async def session(session_factory):
    async with session_factory() as db_session:
        yield db_session
        await db_session.rollback()

@pytest.fixture
def notification_message_producer_mock():
    producer = AsyncMock()
    producer.notification_read = AsyncMock()
    producer.send_to_dlq = AsyncMock()
    return producer

@pytest.fixture
def container(postgres_container, notification_message_producer_mock) -> Container:
    container = Container()
    container.config.override({
        "db_host": postgres_container.get_container_host_ip(),
        "db_port": int(postgres_container.get_exposed_port(5432)),
        "db_user": postgres_container.username,
        "db_password": postgres_container.password,
        "db_name": postgres_container.dbname,
        "kafka_broker": "localhost:9092",
        "kafka_notification_topic": "test-notification-topic",
        "kafka_notification_producer_topic": "test-notification-producer-topic",
    })
    container.notification_message_producer.override(notification_message_producer_mock)
    return container