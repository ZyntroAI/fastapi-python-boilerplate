from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Literal

import httpx

HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


class AdapterError(Exception):
    """Base error for external tool adapter failures."""

    def __init__(self, message: str, *, retryable: bool, status_code: int | None = None) -> None:
        super().__init__(message)
        self.retryable = retryable
        self.status_code = status_code


class RetryableAdapterError(AdapterError):
    """Transient failure safe to retry within MAX_ATTEMPTS and backoff bounds."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message, retryable=True, status_code=status_code)


class NonRetryableAdapterError(AdapterError):
    """Deterministic or auth/validation failure that should not be retried."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message, retryable=False, status_code=status_code)


@dataclass(frozen=True)
class GitHubAdapterConfig:
    token: str | None
    base_url: str = "https://api.github.com"
    api_version: str = "2022-11-28"
    timeout_seconds: float = 30.0
    max_attempts: int = 3
    retry_base_seconds: float = 2.0
    retry_max_seconds: float = 60.0


@dataclass(frozen=True)
class ToolInvocationResult:
    ok: bool
    status_code: int
    data: dict[str, Any] | list[Any] | None = None
    attempts_used: int = 1
    meta: dict[str, Any] = field(default_factory=dict)


class GitHubToolAdapter:
    """Async GitHub REST adapter with timeout, error mapping, and idempotent retries."""

    name: str = "github"

    def __init__(
        self,
        config: GitHubAdapterConfig,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._config = config
        self._owns_client = client is None
        headers: dict[str, str] = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": config.api_version,
        }
        if config.token:
            headers["Authorization"] = f"Bearer {config.token}"

        self._client = client or httpx.AsyncClient(
            base_url=config.base_url.rstrip("/"),
            headers=headers,
            timeout=httpx.Timeout(config.timeout_seconds),
        )

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    def _compute_backoff(self, attempt: int) -> float:
        return min(
            self._config.retry_max_seconds,
            self._config.retry_base_seconds * (2 ** max(0, attempt - 1)),
        )

    def _map_response_error(self, response: httpx.Response) -> AdapterError:
        status = response.status_code
        retry_after
