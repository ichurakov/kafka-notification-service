import logging
from collections.abc import AsyncGenerator, Generator

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, async_sessionmaker
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.core.config import AppConfig, load_raw_settings

logger = logging.getLogger(__name__)


def build_async_engine_url_from_config() -> str:
    raw_settings = load_raw_settings(AppConfig)
    return build_engine_url(host=raw_settings['db_host'], port=raw_settings['db_port'], user=raw_settings['db_user'],
                            password=raw_settings['db_password'], db_name=raw_settings['db_name'])


def build_engine_url(host: str, port: int, user: str, password: str, db_name: str) -> str:
    return f'postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}'


async def init_db_engine(
        host: str,
        port: int,
        user: str,
        password: str,
        db_name: str,
) -> AsyncGenerator[AsyncEngine, None]:
    url = build_engine_url(host=host, port=port, user=user, password=password, db_name=db_name)
    engine = create_async_engine(
        url,
        echo=True,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )
    logger.info(f"[DB] Engine created => {host}:{port}/{db_name}")
    yield engine
    await engine.dispose()
    logger.info("[DB] Engine disposed, all connections closed")


def init_session_factory(
        engine: AsyncEngine,
) -> Generator[async_sessionmaker[AsyncSession], None, None]:
    factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )
    logger.info("[DB] Session factory ready")
    yield factory
    logger.info("[DB] Session factory closed")
