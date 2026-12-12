# app/config.py
# Compatibility re-export. The canonical settings module is app/core/config.py.
# Kept so existing imports (app/main.py, app/env.py, api/*) keep working.
from app.core.config import Settings, SettingsDep, get_settings

__all__ = ["Settings", "SettingsDep", "get_settings"]
from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRET = "dev-only-insecure-secret"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "FastAPI Boilerplate"
    ENV: Literal["local", "dev", "staging", "prod"] = "local"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str = "postgresql+asyncpg://app:app@localhost:5432/app"
    REDIS_URL: str | None = None

    SECRET_KEY: SecretStr = SecretStr(_DEV_SECRET)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    CORS_ORIGINS: str = "http://localhost:3000"   # comma-separated
    TRUSTED_PROXIES: str = ""                     # comma-separated IPs

    ANTHROPIC_API_KEY: SecretStr | None = None
    ANTHROPIC_DEFAULT_MODEL: str = "claude-sonnet-5-5"
    ANTHROPIC_TIMEOUT_SECONDS: float = 120.0

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def trusted_proxies(self) -> frozenset[str]:
        return frozenset(p.strip() for p in self.TRUSTED_PROXIES.split(",") if p.strip())

    @model_validator(mode="after")
    def _prod_guards(self) -> "Settings":
        if self.ENV != "prod":
            return self
        secret = self.SECRET_KEY.get_secret_value()
        if secret == _DEV_SECRET or len(secret) < 32:
            raise ValueError("SECRET_KEY must be a random value of at least 32 characters")
        if "*" in self.cors_origins:
            raise ValueError("Wildcard CORS origins are not allowed in prod")
        if not self.REDIS_URL:
            raise ValueError("REDIS_URL is required in prod (rate limiting)")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
