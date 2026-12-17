from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "fastapi-boilerplate"
    debug: bool = False

    # Database & Connection Pool
    database_url: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/app")
    db_pool_size: int = Field(default=20, ge=1)
    db_max_overflow: int = Field(default=10, ge=0)
    db_pool_timeout: int = Field(default=30, ge=1)
    db_pool_recycle: int = Field(default=3600, ge=60)
    db_pool_pre_ping: bool = True

    # Row-Level Security (RLS) & Transaction Timeout
    db_rls_tenant_param: str = Field(
        default="app.current_tenant_id",
        pattern=r"^[a-z_]+\.[a-z_]+$",
    )
    db_statement_timeout_ms: int | None = Field(default=15_000, ge=100)


@lru_cache
def get_settings() -> Settings:
    return Settings()
