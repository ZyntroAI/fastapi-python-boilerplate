# app/config.py — the only configuration source
from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from fastapi import Depends
from pydantic import AliasChoices, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRETS = frozenset({"change-me-in-production-jwt-secret", "dev-only-insecure-secret"})
_MIN_SECRET_LENGTH = 32  # 256 bits, minimum for HS256
_STRICT_ENVS = frozenset({"staging", "production"})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    env: Literal["development", "test", "staging", "production"] = Field(
        default="development", validation_alias=AliasChoices("ENV", "ENVIRONMENT")
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # No default credentials: DATABASE_URL must come from the environment.
    database_url: str
    db_pool_size: int = Field(default=5, ge=1, le=50)
    db_max_overflow: int = Field(default=2, ge=0, le=50)
    db_pool_timeout: float = Field(default=10.0, gt=0)
    db_pool_recycle: int = Field(default=1800, ge=60)
    db_pool_pre_ping: bool = True

    redis_url: str | None = None

    jwt_secret: SecretStr = SecretStr("dev-only-insecure-secret")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=30, ge=1)

    cors_origins: str = "http://localhost:3000"  # comma-separated
    trusted_proxies: str = ""  # comma-separated
    rate_limit_per_minute: int = Field(default=60, ge=1)

    hook_secret: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    anthropic_timeout_seconds: float = Field(default=120.0, gt=0)
    otlp_endpoint: str | None = None
    # Copy worker_*, lease_*, heartbeat_*, retry_*, task_timeout_* from the old AppSettings.

    @property
    def is_production(self) -> bool:
        return self.env == "production"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def trusted_proxy_set(self) -> frozenset[str]:
        return frozenset(p.strip() for p in self.trusted_proxies.split(",") if p.strip())

    @model_validator(mode="after")
    def _enforce_environment_rules(self) -> Settings:
        if self.database_url.startswith("postgresql://"):
            self.database_url = "postgresql+asyncpg://" + self.database_url.removeprefix("postgresql://")

        if self.env in _STRICT_ENVS:
            if not self.database_url.startswith("postgresql+asyncpg://"):
                raise ValueError("DATABASE_URL must be PostgreSQL in staging/production")
            secret = self.jwt_secret.get_secret_value()
            if secret in _DEV_SECRETS or len(secret) < _MIN_SECRET_LENGTH:
                raise ValueError(f"JWT_SECRET must be random and at least {_MIN_SECRET_LENGTH} characters")
            if "*" in self.cors_origin_list:
                raise ValueError("Wildcard CORS origins are not allowed in staging/production")
            if not self.redis_url:
                raise ValueError("REDIS_URL is required in staging/production")

        if self.is_production and self.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY is required in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]
