from dependency_injector import containers, providers

from app.core.config import AppConfig


class Container(containers.DeclarativeContainer):
    config: AppConfig = providers.Singleton(AppConfig)
