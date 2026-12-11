"""Typed application settings, read from the environment or api/.env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SECURECHECK_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SecureCheck API"
    api_version: str = "0.1.0"
    environment: str = "development"
    ai_provider: str = "mock"
    ai_api_key: str = ""
    ai_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4o-mini"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    database_path: str = "securecheck.db"
    verification_ttl_minutes: int = 60
    verification_mode: str = "mock"
    verification_mock_fail_domains: str = "fail.example"
    scan_mode: str = "mock"
    scan_timeout_seconds: int = 10
    max_upload_bytes: int = 5 * 1024 * 1024
    seed_demo: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def mock_mode(self) -> bool:
        return self.ai_provider == "mock"

    @property
    def verification_fail_domains(self) -> set[str]:
        return {
            domain.strip().lower()
            for domain in self.verification_mock_fail_domains.split(",")
            if domain.strip()
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
