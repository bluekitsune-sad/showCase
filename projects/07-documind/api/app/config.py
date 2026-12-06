"""Typed application settings, read from the environment or api/.env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DOCUMIND_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DocuMind API"
    api_version: str = "0.2.0"
    environment: str = "development"
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    retrieval_top_k: int = 4
    retrieval_min_score: float = 0.02
    embedding_model: str = "local-hash-v1"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    database_path: str = "documind.db"
    max_upload_bytes: int = 15 * 1024 * 1024
    chunk_size: int = 900
    chunk_overlap: int = 150
    embedding_dim: int = 256
    seed_demo: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def mock_mode(self) -> bool:
        return self.llm_provider == "mock"


@lru_cache
def get_settings() -> Settings:
    return Settings()
