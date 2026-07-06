"""Central configuration, loaded from environment variables / .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Anthropic / LLM ---
    anthropic_api_key: str = Field(default="", description="API key controlled by the site owner.")
    chat_model: str = Field(default="claude-haiku-4-5", description="Fast, cheap model for factual Q&A.")
    digest_model: str = Field(default="claude-sonnet-5", description="Model used to draft the daily digest.")

    # --- Knowledge base / ingestion ---
    knowledge_base_path: Path = Field(default=Path("data/sample_products.json"))
    embedding_model_name: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")

    # --- Vector store ---
    vector_store_backend: str = Field(default="faiss", description="'faiss' or 'pinecone'.")
    faiss_index_path: Path = Field(default=Path(".cache/faiss_index"))
    pinecone_api_key: str = Field(default="")
    pinecone_index_name: str = Field(default="specsage-products")
    pinecone_environment: str = Field(default="")

    # --- Automation / digest ---
    digest_state_path: Path = Field(default=Path(".cache/digest_state.json"))
    notification_channel: str = Field(default="email", description="'email' or 'slack'.")

    smtp_host: str = Field(default="")
    smtp_port: int = Field(default=587)
    smtp_username: str = Field(default="")
    smtp_password: str = Field(default="")
    smtp_from_address: str = Field(default="")
    digest_recipients: str = Field(default="", description="Comma-separated email addresses.")

    slack_webhook_url: str = Field(default="")

    # --- API ---
    api_cors_origins: str = Field(default="*")

    @property
    def digest_recipient_list(self) -> list[str]:
        return [addr.strip() for addr in self.digest_recipients.split(",") if addr.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
