from __future__ import annotations

from typing import Any

import httpx
import pytest

from app.adapters.github_adapter import (
    GitHubAdapterConfig,
    GitHubToolAdapter,
    NonRetryableAdapterError,
    RetryableAdapterError,
)


def _make_config(**overrides: Any) -> GitHubAdapterConfig:
    defaults: dict[str, Any] = {
        "token": "test-github-token",
        "base_url": "https://api.github.com",
        "timeout_seconds": 2.0,
        "max_attempts": 3,
        "retry_base_seconds": 0.01,
        "retry_max_seconds": 0.05,
    }
    defaults.update(overrides)
    return GitHubAdapterConfig(**defaults)


@pytest.mark.asyncio
async def test_retries_on_429_and_5xx_then_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    attempts = 0
    observed_delays: list[float] = []

    async def fake_sleep(delay: float) -> None:
        observed_delays.append(delay)

    monkeypatch.setattr("app.adapters.github_adapter.asyncio.sleep", fake_sleep)

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        assert request.headers["Authorization"] == "Bearer test-github-token"
        assert request.headers["Idempotency-Key"] == "idem-100"

        if attempts == 1:
            return httpx.Response(
                status_code=429,
                headers={"Retry-After": "1"},
                json={"message": "API rate limit exceeded"},
            )
        if attempts == 2:
            return httpx.Response(
                status_code=503,
                json={"message": "Service unavailable"},
            )
        return httpx.Response(
            status_code=200,
            json={"id": 42, "name": "fastapi-python-boilerplate"},
        )

    transport = httpx.MockTransport(handler)
    config = _make_config(
        max_attempts=3,
        retry_base_seconds=0.5,
        retry_max_seconds=2.0,
    )

    async with httpx.AsyncClient(
        transport=transport,
        base_url="https://api.github.com",
    ) as client:
        adapter = GitHubToolAdapter(config=config, client=client)
        result = await adapter.execute(
            {"method": "POST", "path": "/user/repos", "json": {"name": "demo"}},
            idempotency_key="idem-100",
        )

    assert attempts == 3
    assert result.ok is True
    assert result.status_code == 200
    assert result.attempts_used == 3
    assert result.data == {"id": 42, "name": "fastapi-python-boilerplate"}
    # Exponential backoff: attempt 1 -> 0.5s, attempt 2 -> 1.0s
    assert observed_delays == [0.5, 1.0]


@pytest.mark.asyncio
async def test_exhausts_retries_on_persistent_500_with_capped_backoff(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = 0
    observed_delays: list[float] = []

    async def fake_sleep(delay: float) -> None:
        observed_delays.append(delay)

    monkeypatch.setattr("app.adapters.github_adapter.asyncio.sleep", fake_sleep)

    async def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(status_code=500, json={"message": "Internal error"})

    transport = httpx.MockTransport(handler)
    config = _make_config(
        max_attempts=3,
        retry_base_seconds=1.0,
        retry_max_seconds=1.5,
    )

    async with httpx.AsyncClient(
        transport=transport,
        base_url="https://api.github.com",
    ) as client:
        adapter = GitHubToolAdapter(config=config, client=client)
        with pytest.raises(RetryableAdapterError) as exc_info:
            await adapter.execute({"method": "GET", "path": "/repos"})

    assert calls == 3
    assert exc_info.value.retryable is True
    assert exc_info.value.status_code == 500
    # Attempt 1 sleeps 1.0s; attempt 2 sleeps min(1.5, 2.0) = 1.5s; no sleep after final attempt
    assert observed_delays == [1.0, 1.5]


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [401, 403, 404, 422])
async def test_does_not_retry_non_retryable_4xx_errors(
    status_code: int,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = 0
    slept = False

    async def fake_sleep(_delay: float) -> None:
        nonlocal slept
        slept = True

    monkeypatch.setattr("app.adapters.github_adapter.asyncio.sleep", fake_sleep)

    async def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(status_code=status_code, json={"message": "Client error"})

    transport = httpx.MockTransport(handler)
    config = _make_config(max_attempts=3)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="https://api.github.com",
    ) as client:
        adapter = GitHubToolAdapter(config=config, client=client)
        with pytest.raises(NonRetryableAdapterError) as exc_info:
            await adapter.execute({"method": "GET", "path": "/repos/org/missing"})

    assert calls == 1
    assert slept is False
    assert exc_info.value.retryable is False
    assert exc_info.value.status_code == status_code


@pytest.mark.asyncio
async def test_rejects_mutating_call_without_idempotency_key() -> None:
    async def handler(_request: httpx.Request) -> httpx.Response:
        raise AssertionError("Transport should not be called without idempotency key")

    transport = httpx.MockTransport(handler)
    config = _make_config()

    async with httpx.AsyncClient(
        transport=transport,
        base_url="https://api.github.com",
    ) as client:
        adapter = GitHubToolAdapter(config=config, client=client)
        with pytest.raises(NonRetryableAdapterError) as exc_info:
            await adapter.execute(
                {"method": "POST", "path": "/user/repos", "json": {"name": "no-key"}}
            )

    assert exc_info.value.retryable is False
