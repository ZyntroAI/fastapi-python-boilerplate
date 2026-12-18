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
    api_v1_str: str = "/api/v1"

    # Auth / Security (เว้นว่างไว้เพื่อให้ fail-closed เป็น 503 ถ้าไม่ได้ตั้งค่า)
    secret_key: str | None = None
    algorithm: str = "HS256"

    # Database & Connection Pool
    # 4 workers x (10 + 10) = 80 connections (ต่ำกว่า default 100 ของ PostgreSQL)
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/app"
    )
    db_pool_size: int = Field(default=10, ge=1)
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

    # Redis & Rate Limiting
    redis_url: str | None = None
    trusted_proxy_set: set[str] = Field(default_factory=set)
    rate_limit_per_minute: int = Field(default=60, ge=1)

    # Anthropic / Claude
    anthropic_api_key: str | None = None
    anthropic_default_model: str | None = None
    # Integrations (Slack & Webhook)
    slack_webhook_url: str | None = None
    slack_bot_token: str | None = None
    slack_default_channel: str | None = None
    webhook_signing_secret: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Tech debt: ใช้ชั่วคราวเพื่อให้โมดูลเก่าที่ import `settings` ทำงานได้
# ควรทยอยเปลี่ยนไปเรียก get_settings() แทน
settings = get_settings()
