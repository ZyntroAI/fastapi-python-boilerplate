docker/app/core/config.py

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
model_config = SettingsConfigDict(
env_file=".env",
env_file_encoding="utf-8",
case_sensitive=False,
extra="ignore",
)

project_name: str = "ZyntroAI FastAPI Boilerplate"

app_env: str = "development"

debug: bool = False

api_timeout: int = Field(default=30, ge=1, le=300)

app_port: int = Field(default=8080, ge=1, le=65535)

allowed_origins: list[str] = Field(
    default_factory=lambda: ["http://localhost:3000"]
)

database_url: str | None = None

redis_url: str = "redis://localhost:6379/0"

@lru_cache(maxsize=1)
def get_settings() -> Settings:
return Settings()

settings = get_settings()
