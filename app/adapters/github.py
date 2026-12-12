"""GitHub REST API tool adapter.

Wraps a small subset of the GitHub API behind the common ``ToolAdapter``
contract. The shared ``AsyncClient`` owns connection pooling and must be
closed via :meth:`aclose` (typically from the application lifespan).
"""

from __future__ import annotations

from typing import Any

import httpx

from app.adapters.base import ToolAdapter, ToolExecution, ToolFailure

_ALLOWED_METHODS = {"GET", "POST", "PATCH", "PUT", "DELETE"}
_TIMEOUT = httpx.Timeout(30.0, connect=10.0)


class GitHubAdapter(ToolAdapter):
    def __init__(self, token: str, base_url: str = "https://api.github.com") -> None:
        if not token:
            raise ValueError("GitHubAdapter requires a personal access token")
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                # GitHub rejects API requests without a User-Agent.
                "User-Agent": "zyntroai-manus-adapter",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=_TIMEOUT,
        )

    async def execute(
        self,
        arguments: dict[str, Any],
        idempotency_key: str,
    ) -> ToolExecution:
        method = str(arguments.get("method", "")).upper()
        path = arguments.get("path")

        if method not in _ALLOWED_METHODS:
            raise ToolFailure("INVALID_ARGUMENTS", retryable=False)
        if not isinstance(path, str) or not path.startswith("/"):
            raise ToolFailure("INVALID_ARGUMENTS", retryable=False)

        body = arguments.get("body")

        try:
            resp = await self.client.request(
                method,
                path,
                json=body,
                headers={"X-GitHub-Idempotency-Key": idempotency_key},
            )
        except httpx.TimeoutException as exc:
            raise ToolFailure("TIMEOUT", retryable=True, outcome_unknown=True) from exc
        except httpx.HTTPError as exc:
            raise ToolFailure("NETWORK_ERROR", retryable=True, outcome_unknown=True) from exc

        if resp.status_code == 422:
            raise ToolFailure("VALIDATION_ERROR", retryable=False)
        if resp.status_code in (401, 403):
            raise ToolFailure("PERMISSION_DENIED", retryable=False)
        if resp.status_code == 429:
            raise ToolFailure("RATE_LIMITED", retryable=True)
        if 500 <= resp.status_code < 600:
            raise ToolFailure("SERVER_ERROR", retryable=True, outcome_unknown=True)
        if 400 <= resp.status_code < 500:
            raise ToolFailure("UPSTREAM_ERROR", retryable=False)

        if resp.status_code == 204 or not resp.content:
            return ToolExecution(data=None)
        return ToolExecution(data=resp.json())

    async def reconcile(
        self,
        idempotency_key: str,
        input_hash: str,  # noqa: ARG002 - kept for interface uniformity
    ) -> str:
        """Best-effort dedup lookup: ``"succeeded" | "not_found" | "unknown"``.

        Note: GitHub has no native idempotency-history endpoint; point this at
        the platform's own operation/audit store when one exists.
        """
        try:
            resp = await self.client.get(
                "/repos/operations",
                params={"idempotency_key": idempotency_key},
            )
        except httpx.HTTPError:
            return "unknown"

        if resp.status_code == 200 and resp.json().get("found"):
            return "succeeded"
        if resp.status_code == 404:
            return "not_found"
        return "unknown"

    async def aclose(self) -> None:
        await self.client.aclose()

    async def __aenter__(self) -> "GitHubAdapter":
        return self

    async def __aexit__(self, *_exc: object) -> None:
        await self.aclose()
