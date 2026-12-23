"""All settings in one place. Values come from environment variables or `.env`."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    qdrant_url: str = "http://localhost:6333"
    qdrant_timeout_seconds: int = 5


@lru_cache
def get_settings() -> Settings:
    return Settings()
