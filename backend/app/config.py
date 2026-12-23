"""All settings in one place. Values come from environment variables or `.env`."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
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

    # Apache 2.0, 283 MB. Says if one text follows from another
    nli_model: str = "cross-encoder/nli-deberta-v3-xsmall"
    nli_revision: str = "a150876415327c80daeff35ca6f68f5ed8cf5c24"
    nli_limit: float = 0.5  # more likely true than not. Not tuned on our questions

    # Any LiteLLM model name works: groq/..., anthropic/..., openai/...
    llm_model: str = "gemini/gemini-3.5-flash-lite"
    # Answers when the main model is slow or fails. Empty: no backup. See DECISIONS.md, U7
    llm_fallback_model: str = "gemini/gemini-3.1-flash-lite"
    llm_fallback_seconds: float = 60  # after a switch, the backup is asked first for this long
    llm_timeout_seconds: float = 10  # the slowest of 242 real calls took 7.0
    llm_retries: int = 1  # for each model
    llm_requests_per_minute: int = 12
    llm_requests_per_day: int = 400
    llm_cache: bool = True  # turned off for final results and latency tests
    cache_dir: str = "../.cache"

    gemini_api_key: SecretStr | None = None
    groq_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None

    saved_answers: int = 200  # 0 turns them off
    saved_answer_seconds: float = 3600

    top_k: int = 5
    search_again: bool = True  # one more search when the first passages prove nothing
    search: Literal["dense", "hybrid"] = "hybrid"
    search_depth: int = 20  # passages each search hands over before the lists are merged
    # From the paper by Cormack et al. (2009). A larger number makes the first ranks count less
    rrf_k: int = 60

    # Apache 2.0, 91 MB, reads at most 512 tokens of question and passage together
    rerank: bool = True
    rerank_model: str = "cross-encoder/ms-marco-MiniLM-L6-v2"
    rerank_revision: str = "233902d25c440f23af6f7d6e94d2946bac0bee0a"
    rerank_depth: int = 10  # candidates it reads; 20 took longer than one second, see DECISIONS.md

    sandbox_socket: str = "../.cache/sandbox/sandbox.sock"
    sandbox_timeout_seconds: float = 15  # more than the sandbox's own limit of 5
    code_retries: int = 2

    # The read-only user. Only `make orders` uses the admin
    orders_url: SecretStr = SecretStr("postgresql://reader:local@localhost:5432/orders")
    orders_admin_url: SecretStr | None = None
    orders_dir: str = "../data/raw"
    query_retries: int = 2

    visitor_per_minute: int = 5
    visitor_per_day: int = 30
    site_token: SecretStr | None = None  # shared with our own website server, see api/ask.py

    def api_key(self, model: str) -> str | None:
        """The key that belongs to the provider in the model's name."""
        provider = model.partition("/")[0]
        key: SecretStr | None = getattr(self, f"{provider}_api_key", None)
        return key.get_secret_value() if key else None


@lru_cache
def get_settings() -> Settings:
    return Settings()
