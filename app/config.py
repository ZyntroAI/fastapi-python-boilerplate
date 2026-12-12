from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_JWT_SECRET = "change-me-in-production-jwt-secret"


class AppSettings(BaseSettings):
    """Runtime configuration loaded from environment variables and optional .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    env: str = Field(default="development", description="Deployment environment name")

    # Supports both DATABASE_URL and database_url via case-insensitive env matching
    database_url: str = Field(
        default="postgresql+psycopg://manus:manus@localhost:5432/manus",
        validation_alias=AliasChoices("DATABASE_URL", "database_url"),
    )

    jwt_secret: str = Field(
        default=DEFAULT_DEV_JWT_SECRET,
        validation_alias=AliasChoices("JWT_SECRET", "jwt_secret"),
    )
    jwt_algorithm: str = Field(default="HS256")

    # Worker & lease settings
    worker_id: str = Field(default="worker-local")
    worker_concurrency: int = Field(default=4, ge=1, le=64)
    lease_seconds: int = Field(default=60, ge=5)
    heartbeat_seconds: int = Field(default=15, ge=1)
    max_attempts: int = Field(default=5, ge=1)
    retry_base_seconds: float = Field(default=2.0, gt=0)
    retry_max_seconds: float = Field(default=300.0, gt=0)
    task_timeout_seconds: float = Field(default=120.0, gt=0)

    # Optional provider credentials
    github_token: str | None = Field(default=None)
    manus_webhook: str | None = Field(default=None)
    manus_secret: str | None = Field(default=None)

    # Optional observability
    otlp_endpoint: str | None = Field(default=None)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(default="INFO")

    @property
    def is_production(self) -> bool:
        return self.env.strip().lower() == "production"

    @model_validator(mode="after")
    def _validate_runtime_invariants(self) -> AppSettings:
        if self.heartbeat_seconds >= self.lease_seconds:
            raise ValueError("HEARTBEAT_SECONDS must be strictly less than LEASE_SECONDS")

        if self.retry_max_seconds < self.retry_base_seconds:
            raise ValueError("RETRY_MAX_SECONDS must be greater than or equal to RETRY_BASE_SECONDS")

        if self.is_production:
            normalized_db = self.database_url.strip().lower()
            if normalized_db.startswith("sqlite"):
                raise ValueError(
                    "SQLite DATABASE_URL is forbidden when ENV=production; use PostgreSQL"
                )

            normalized_secret = self.jwt_secret.strip()
            if not normalized_secret or normalized_secret == DEFAULT_DEV_JWT_SECRET:
                raise ValueError(
                    "Default or empty JWT_SECRET is forbidden when ENV=production"
                )

        return self


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return a cached settings instance so startup guards run once per process."""
    return AppSettings()
