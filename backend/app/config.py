"""All settings in one place. Values come from environment variables or `.env`."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    qdrant_url: str = "http://localhost:6333"
    qdrant_timeout_seconds: int = 5
    collection: str = "documents"

    documents_dir: str = "../data/documents"
    chunk_report: str = "../data/chunk_report.json"

    # MIT licence, 384 numbers per vector, reads at most 512 tokens, runs on a CPU
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_revision: str = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
    chunk_tokens: int = 400
    chunk_overlap: int = 50


@lru_cache
def get_settings() -> Settings:
    return Settings()
