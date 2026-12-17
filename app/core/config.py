from enum import Enum
from functools import lru_cache
from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    LOCAL = "local"
    TEST = "test"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",  # ค่าเริ่มต้นของ pydantic-settings ช่วยจับคีย์พิมพ์ผิด
        # หากต้องแชร์ .env กับหลายโมดูล อาจเปลี่ยนเป็น dotenv_filtering="only_existing"
    )

    # Core
    APP_NAME: str = "fastapi-python-boilerplate"
    ENVIRONMENT: Environment = Environment.LOCAL
    DEBUG: bool = False
    RELOAD: bool = False

    # Database
    DATABASE_URL: str = Field(
        ...,
        validation_alias=AliasChoices("DATABASE_URL", "POSTGRES_URL"),
    )
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600

    # Security (ตัวอย่างการบังคับความยาวขั้นต่ำด้วย Field)
    SECRET_KEY: str = Field(..., min_length=32)
    ALLOWED_ORIGINS: list[str] = Field(default_factory=list)

    # Observability
    OTEL_EXPORTER_OTLP_ENDPOINT: str | None = None
    SENTRY_DSN: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
