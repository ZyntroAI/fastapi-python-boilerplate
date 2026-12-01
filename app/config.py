"""Central settings (next step #6).

Install: pip install pydantic-settings
Reads everything from environment variables / a .env file, replacing the
ad-hoc os.getenv() calls scattered across middleware modules.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    cors_origins: str = "http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000"
    rate_limit_per_minute: int = 60
    rate_limit_window_seconds: int = 60
    hook_secret: str = ""
    hook_max_skew_seconds: int = 300
    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"
    redis_url: str | None = None
    trusted_hosts: str = "localhost,127.0.0.1"
    sentry_dsn: str = ""
    environment: str = "development"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def trusted_host_list(self) -> list[str]:
        return [h.strip() for h in self.trusted_hosts.split(",") if h.strip()]


settings = Settings()
