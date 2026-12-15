from __future__ import annotations

import os
import socket
from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_JWT_SECRET = "change-me-in-production-jwt-secret"
DEFAULT_DEV_DATABASE_URL = "postgresql+psycopg://manus:manus@localhost:5432/manus"
MIN_PRODUCTION_JWT_SECRET_LENGTH = 32  # 256 bits, the minimum for HS256


def _default_worker_id() -> str:
    """Unique per pod and per uvicorn worker process. Lease ownership depends on this."""
    host = os.getenv("HOSTNAME") or socket.gethostname()
    return f"{host}-{os.getpid()}"


class AppSettings(BaseSettings):
    """Runtime configuration loaded from environment variables and optional .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,  # DATABASE_URL and database_url both match the fields below
    )

    # Closed set: a typo such as "prod" fails at startup instead of skipping production guards.
    env: Literal["development", "test", "staging", "production"] = "development"

    database_url: str = DEFAULT_DEV_DATABASE_URL
    jwt_secret: str = DEFAULT_DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"

    # Database pool. Size against Postgres max_connections:
    # total = (db_pool_size + db_max_overflow) * uvicorn_workers * pods
    db_pool_size: int = Field(default=5, ge=1, le=50)
    db_max_overflow: int = Field(default=2, ge=0, le=50)
    db_pool_timeout: float = Field(default=10.0, gt=0)
    db_pool_recycle: int = Field(default=1800, ge=60)
    db_pool_pre_ping: bool = True

    # Worker & lease settings
    worker_id: str = Field(default_factory=_default_worker_id)
    worker_concurrency: int = Field(default=4, ge=1, le=64)
    lease_seconds: int = Field(default=60, ge=5)
    heartbeat_seconds: int = Field(default=15, ge=1)
    max_attempts: int = Field(default=5, ge=1)
    retry_base_seconds: float = Field(default=2.0, gt=0)
    retry_max_seconds: float = Field(default=300.0, gt=0)
    task_timeout_seconds: float = Field(default=120.0, gt=0)

    # Provider credentials
    anthropic_api_key: str | None = None
    github_token: str | None = None
    manus_webhook: str | None = None
    manus_secret: str | None = None

    # Observability
    otlp_endpoint: str | None = None
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @property
    def is_production(self) -> bool:
        return self.env == "production"

    @model_validator(mode="after")
    def _validate_runtime_invariants(self) -> AppSettings:
        if self.heartbeat_seconds >= self.lease_seconds:
            raise ValueError("HEARTBEAT_SECONDS must be strictly less than LEASE_SECONDS")

        if self.retry_max_seconds < self.retry_base_seconds:
            raise ValueError("RETRY_MAX_SECONDS must be greater than or equal to RETRY_BASE_SECONDS")

        if self.is_production:
            db = self.database_url.strip()
            if not db or db == DEFAULT_DEV_DATABASE_URL:
                raise ValueError("DATABASE_URL must be set explicitly when ENV=production")
            if db.lower().startswith("sqlite"):
                raise ValueError("SQLite DATABASE_URL is forbidden when ENV=production; use PostgreSQL")

            secret = self.jwt_secret.strip()
            if not secret or secret == DEFAULT_DEV_JWT_SECRET:
                raise ValueError("Default or empty JWT_SECRET is forbidden when ENV=production")
            if len(secret) < MIN_PRODUCTION_JWT_SECRET_LENGTH:
                raise ValueError(
                    f"JWT_SECRET must be at least {MIN_PRODUCTION_JWT_SECRET_LENGTH} "
                    "characters when ENV=production"
                )

            # Remove this check if this deployment never calls Claude.
            if not self.anthropic_api_key:
                raise ValueError("ANTHROPIC_API_KEY is required when ENV=production")

        return self


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return a cached settings instance so startup guards run once per process."""
    return AppSettings()
