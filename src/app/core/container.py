from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app.core.config import AppConfig
from app.core.database import init_db_engine, init_session_factory


class Container(containers.DeclarativeContainer):
    config: AppConfig = providers.Singleton(AppConfig)

    db_engine: providers.Resource[AsyncEngine] = providers.Resource(
        init_db_engine,
        host=config.provided.db_host,
        port=config.provided.db_port,
        user=config.provided.db_user,
        password=config.provided.db_password,
        db_name=config.provided.db_name,
    )

    db_session_factory: providers.Resource[async_sessionmaker] = providers.Resource(
        init_session_factory,
        engine=db_engine,
    )