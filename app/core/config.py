# app/core/config.py
from functools import lru_cache
from typing import Annotated, Literal, Self

from fastapi import Depends
from pydantic import AliasChoices, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRET = "dev-only-insecure-secret"
_ENV_ALIASES: dict[str, str] = {"dev": "development", "prod": "production"}
_STRICT_ENVS = frozenset({"staging", "production"})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_NAME: str = "FastAPI Boilerplate"
    ENVIRONMENT: Literal["local", "development", "staging", "production"] = Field(
        default="local",
        validation_alias=AliasChoices("ENVIRONMENT", "ENV"),
    )
    DEBUG: bool = False
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str
    DATABASE_ECHO: bool = False
    DATABASE_POOL_SIZE: int = Field(default=10, ge=1, le=100)
    DATABASE_MAX_OVERFLOW: int = Field(default=20, ge=0, le=100)

    REDIS_URL: str | None = None

    SECRET_KEY: SecretStr = SecretStr(_DEV_SECRET)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    CORS_ORIGINS: str = "http://localhost:3000"
    TRUSTED_PROXIES: str = ""
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, ge=1)

    HOOK_SECRET: SecretStr | None = None
    SLACK_AST10_WEBHOOK: SecretStr | None = None
    OBSIDIAN_VAULT_PATH: str = ""

    ANTHROPIC_API_KEY: SecretStr | None = None
    ANTHROPIC_DEFAULT_MODEL: str = "claude-sonnet-5-5"
    ANTHROPIC_TIMEOUT_SECONDS: float = 120.0

    @field_validator("ENVIRONMENT", mode="before")
    @classmethod
    def _normalize_environment(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            return _ENV_ALIASES.get(normalized, normalized)
        return value

    @field_validator("DATABASE_URL")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgresql://"):
            value = value.replace("postgresql://", "postgresql+asyncpg://", 1)
        if not value.startswith("postgresql+asyncpg://"):
            raise ValueError("DATABASE_URL must be a PostgreSQL URL")
        return value

    @model_validator(mode="after")
    def _enforce_strict_environment_rules(self) -> Self:
        if self.ENVIRONMENT not in _STRICT_ENVS:
            return self
        secret = self.SECRET_KEY.get_secret_value()
        if secret == _DEV_SECRET or len(secret) < 32:
            raise ValueError("SECRET_KEY must be a random value of at least 32 characters")
        if self.DEBUG:
            raise ValueError("DEBUG must be False in staging/production")
        if "*" in self.cors_origins:
            raise ValueError("Wildcard CORS origins are not allowed in staging/production")
        if not self.REDIS_URL:
            raise ValueError("REDIS_URL is required in staging/production (rate limiting)")
        return self

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def trusted_proxies(self) -> frozenset[str]:
        return frozenset(p.strip() for p in self.TRUSTED_PROXIES.split(",") if p.strip())

    @property
    def is_strict_environment(self) -> bool:
        return self.ENVIRONMENT in _STRICT_ENVS


@lru_cache
def get_settings() -> Settings:
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]

# app/config.py — compatibility re-export; canonical module is app/core/config.py
from app.core.config import Settings, SettingsDep, get_settings

__all__ = ["Settings", "SettingsDep", "get_settings"]
