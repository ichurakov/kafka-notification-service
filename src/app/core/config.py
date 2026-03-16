from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic_settings.sources import (
    InitSettingsSource,
    EnvSettingsSource,
    DotEnvSettingsSource,
    SecretsSettingsSource,
)


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        env_ignore_empty=True,
        validate_assignment=True,
        env_file_encoding='utf-8',
        env_nested_delimiter='__',
        extra='ignore'
    )

    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str

    kafka_broker: str
    kafka_notification_topic: str
    kafka_notification_producer_topic: str


def load_raw_settings(settings_cls: type[BaseSettings], init_kwargs: dict[str, Any] = None) -> dict[str, Any]:
    init_kwargs = init_kwargs or {}
    init = InitSettingsSource(settings_cls, init_kwargs)
    env = EnvSettingsSource(settings_cls)
    dotenv = DotEnvSettingsSource(settings_cls)
    secrets = SecretsSettingsSource(settings_cls)

    raw = {}

    for source in (init, env, dotenv, secrets):
        raw.update(source())

    return raw
