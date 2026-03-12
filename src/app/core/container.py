from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app.core.config import AppConfig
from app.core.database import init_db_engine, init_session_factory
from app.repository.notification_repository import NotificationRepository
from app.service.user_notification_service import UserNotificationService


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

    notification_repository_factory = providers.Factory(NotificationRepository, session=providers.Dependency())

    user_notification_service = providers.Singleton(
        UserNotificationService,
        notification_repository_factory=notification_repository_factory.provider,
    )