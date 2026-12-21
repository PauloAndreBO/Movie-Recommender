from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação, lidas do ambiente ou do arquivo .env."""

    app_name: str = "Movie Recommender"
    app_version: str = "0.1.0"
    database_url: str = "sqlite:///./movie_recommender.db"
    secret_key: SecretStr = Field(min_length=32)  # obrigatória, sem padrão
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()