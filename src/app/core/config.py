from pydantic_settings import BaseSettings, SettingsConfigDict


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
