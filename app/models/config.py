from __future__ import annotations

from functools import lru_cache
from typing import Final, Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_DATABASE_URL: Final[str] = "postgresql+asyncpg://postgres:postgres@localhost:5432/app"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["development", "test", "production"] = "development"
    app_name: str = "fastapi-boilerplate"
    debug: bool = False
    api_v1_str: str = "/api/v1"

    # Comma-separated. Read through cors_origin_list so env parsing stays simple.
    cors_origins: str = "http://localhost:3000"

    # Secrets are SecretStr: repr(), logs and tracebacks never show their values.
    # Call .get_secret_value() where the raw value is needed.
    secret_key: SecretStr | None = None
    algorithm: str = "HS256"

    # Database & connection pool (4 workers x (10 + 10) = 80 connections, below PostgreSQL's default of 100)
    database_url: str = _DEV_DATABASE_URL
    db_pool_size: int = Field(default=10, ge=1)
    db_max_overflow: int = Field(default=10, ge=0)
    db_pool_timeout: int = Field(default=30, ge=1)
    db_pool_recycle: int = Field(default=3600, ge=60)
    db_pool_pre_ping: bool = True

    # Row-level security & transaction timeout
    db_rls_tenant_param: str = Field(
        default="app.current_tenant_id",
        pattern=r"^[a-z_]+\.[a-z_]+$",
    )
    db_statement_timeout_ms: int | None = Field(default=15_000, ge=100)

    # Redis & rate limiting
    redis_url: str | None = None
    trusted_proxy_set: set[str] = Field(default_factory=set)
    rate_limit_per_minute: int = Field(default=60, ge=1)

    # Anthropic
    anthropic_api_key: SecretStr | None = None
    anthropic_default_model: str | None = None

    # Integrations
    slack_webhook_url: str | None = None
    slack_bot_token: SecretStr | None = None
    slack_default_channel: str | None = None
    webhook_signing_secret: SecretStr | None = None

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @model_validator(mode="after")
    def _validate_settings(self) -> Settings:
        if "*" in self.cors_origin_list:
            # The app sends credentials, and browsers reject a wildcard origin in that case.
            raise ValueError("CORS_ORIGINS must not contain '*' when credentials are allowed")
        if self.environment == "production":
            if self.database_url == _DEV_DATABASE_URL:
                raise ValueError("DATABASE_URL must be set explicitly in production")
            if self.secret_key is None:
                raise ValueError("SECRET_KEY must be set in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
