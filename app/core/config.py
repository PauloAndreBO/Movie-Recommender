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

    # Origens liberadas no CORS, separadas por vírgula. Vazio = CORS desligado.
    cors_origins: str = ""
    # Pôsteres (opcional): sem token, os filmes aparecem sem imagem.
    tmdb_api_token: SecretStr | None = None
    # IA generativa (opcional): sem chave, os recursos de IA ficam desligados.
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.1-flash-lite"
    # Usado quando o modelo principal está sobrecarregado. Vazio = sem reserva.
    gemini_fallback_model: str = ""
    # Nível de raciocínio do modelo ("low" responde mais rápido). Vazio = padrão.
    gemini_thinking_level: str = "low"
    llm_timeout_seconds: float = 45.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()