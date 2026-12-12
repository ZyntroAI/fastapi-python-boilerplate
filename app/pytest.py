from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.config import DEFAULT_DEV_JWT_SECRET, AppSettings, get_settings


def _clear_env(monkeypatch: pytest.MonkeyPatch, keys: list[str]) -> None:
    for key in keys:
        monkeypatch.delenv(key, raising=False)


def test_valid_local_default_config(monkeypatch: pytest.MonkeyPatch) -> None:
    env_keys = [
        "ENV",
        "DATABASE_URL",
        "database_url",
        "JWT_SECRET",
        "jwt_secret",
        "WORKER_ID",
        "WORKER_CONCURRENCY",
        "LEASE_SECONDS",
        "HEARTBEAT_SECONDS",
        "MAX_ATTEMPTS",
        "RETRY_BASE_SECONDS",
        "RETRY_MAX_SECONDS",
        "TASK_TIMEOUT_SECONDS",
        "GITHUB_TOKEN",
        "MANUS_WEBHOOK",
        "MANUS_SECRET",
        "OTLP_ENDPOINT",
        "LOG_LEVEL",
    ]
    _clear_env(monkeypatch, env_keys)

    # Prevent loading a real local .env file during isolated unit tests
    settings = AppSettings(_env_file=None)  # type: ignore[call-arg]

    assert settings.env == "development"
    assert settings.is_production is False
    assert settings.database_url == "postgresql+psycopg://manus:manus@localhost:5432/manus"
    assert settings.jwt_secret == DEFAULT_DEV_JWT_SECRET
    assert settings.worker_id == "worker-local"
    assert settings.worker_concurrency == 4
    assert settings.lease_seconds == 60
    assert settings.heartbeat_seconds == 15
    assert settings.max_attempts == 5
    assert settings.retry_base_seconds == 2.0
    assert settings.retry_max_seconds == 300.0
    assert settings.task_timeout_seconds == 120.0


def test_local_sqlite_allowed_when_not_production(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///./local_dev.db")

    settings = AppSettings(_env_file=None)  # type: ignore[call-arg]

    assert settings.is_production is False
    assert settings.database_url == "sqlite+aiosqlite:///./local_dev.db"


@pytest.mark.parametrize(
    "sqlite_url",
    [
        "sqlite:///./prod.db",
        "sqlite+aiosqlite:///./prod.db",
        "SQLITE+PSYCOPG://localhost/test",
    ],
)
def test_production_rejects_sqlite_database_url(
    monkeypatch: pytest.MonkeyPatch,
    sqlite_url: str,
) -> None:
    monkeypatch.setenv("ENV", "production")
    monkeypatch.setenv("DATABASE_URL", sqlite_url)
    monkeypatch.setenv("JWT_SECRET", "strong-non-default-production-secret-123")

    with pytest.raises(ValidationError) as exc_info:
        AppSettings(_env_file=None)  # type: ignore[call-arg]

    assert "SQLite DATABASE_URL is forbidden when ENV=production" in str(exc_info.value)


@pytest.mark.parametrize(
    "bad_secret",
    [
        DEFAULT_DEV_JWT_SECRET,
        "",
        "   ",
    ],
)
def test_production_rejects_default_or_blank_jwt_secret(
    monkeypatch: pytest.MonkeyPatch,
    bad_secret: str,
) -> None:
    monkeypatch.setenv("ENV", "production")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://manus:secret@db.internal:5432/manus")
    monkeypatch.setenv("JWT_SECRET", bad_secret)

    with pytest.raises(ValidationError) as exc_info:
        AppSettings(_env_file=None)  # type: ignore[call-arg]

    assert "Default or empty JWT_SECRET is forbidden when ENV=production" in str(exc_info.value)


def test_production_accepts_postgres_and_custom_jwt_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ENV", "production")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://manus:secret@db.internal:5432/manus")
    monkeypatch.setenv("JWT_SECRET", "prod-signing-key-987654321")
    monkeypatch.setenv("WORKER_CONCURRENCY", "8")
    monkeypatch.setenv("LEASE_SECONDS", "90")
    monkeypatch.setenv("HEARTBEAT_SECONDS", "20")

    settings = AppSettings(_env_file=None)  # type: ignore[call-arg]

    assert settings.is_production is True
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.jwt_secret == "prod-signing-key-987654321"
    assert settings.worker_concurrency == 8
    assert settings.lease_seconds == 90
    assert settings.heartbeat_seconds == 20


def test_heartbeat_must_be_less_than_lease_seconds(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEASE_SECONDS", "30")
    monkeypatch.setenv("HEARTBEAT_SECONDS", "30")

    with pytest.raises(ValidationError) as exc_info:
        AppSettings(_env_file=None)  # type: ignore[call-arg]

    assert "HEARTBEAT_SECONDS must be strictly less than LEASE_SECONDS" in str(exc_info.value)


def test_get_settings_cache_can_be_cleared(monkeypatch: pytest.MonkeyPatch) -> None:
    get_settings.cache_clear()
    monkeypatch.setenv("ENV", "staging")
    monkeypatch.setenv("WORKER_ID", "worker-staging-1")

    first = get_settings()
    assert first.worker_id == "worker-staging-1"

    monkeypatch.setenv("WORKER_ID", "worker-staging-2")
    # Still cached until cache_clear() is called
    assert get_settings().worker_id == "worker-staging-1"

    get_settings.cache_clear()
    second = get_settings()
    assert second.worker_id == "worker-staging-2"
    get_settings.cache_clear()
