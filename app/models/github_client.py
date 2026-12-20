"""Async GitHub REST client for the repository migrator (issue #64).

- One pooled ``httpx.AsyncClient`` per migration run, closed via ``async with``.
- Explicit timeouts. Retries are limited to requests that are safe to repeat:
  429 and rate-limit 403 for any verb (GitHub did not process the request), and
  5xx or transport errors for GET only.
- Honors ``Retry-After`` and ``X-RateLimit-Reset``, with capped exponential backoff.
- The token is a SecretStr and never appears in logs or exception text.
"""

from __future__ import annotations

import asyncio
import logging
import time
from types import TracebackType
from typing import Any, Final, Self, cast

import httpx
from pydantic import SecretStr

logger = logging.getLogger(__name__)

API_BASE_URL: Final[str] = "https://api.github.com"
API_VERSION: Final[str] = "2022-11-28"
MAX_ATTEMPTS: Final[int] = 4
_MAX_WAIT_S: Final[float] = 60.0
_RETRYABLE_5XX: Final[frozenset[int]] = frozenset({500, 502, 503, 504})


class GitHubAPIError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(f"GitHub API returned {status_code}: {message}")
        self.status_code = status_code


def _should_retry(method: str, response: httpx.Response) -> bool:
    status = response.status_code
    if status == 429 or (status == 403 and "Retry-After" in response.headers):
        return True
    return method == "GET" and status in _RETRYABLE_5XX


def _wait_seconds(response: httpx.Response, attempt: int) -> float:
    retry_after = response.headers.get("Retry-After", "")
    if retry_after.isdigit():
        return min(float(retry_after), _MAX_WAIT_S)
    reset = response.headers.get("X-RateLimit-Reset", "")
    if reset.isdigit():
        return min(max(int(reset) - time.time(), 0.0), _MAX_WAIT_S)
    return min(2.0**attempt, _MAX_WAIT_S)


def _error_message(response: httpx.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        return response.reason_phrase
    if isinstance(body, dict):
        return str(cast(dict[str, Any], body).get("message", response.reason_phrase))[:200]
    return response.reason_phrase


class GitHubClient:
    def __init__(
        self,
        token: SecretStr,
        *,
        timeout_s: float = 30.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._http = httpx.AsyncClient(
            base_url=API_BASE_URL,
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": API_VERSION,
                "Authorization": f"Bearer {token.get_secret_value()}",
            },
            timeout=httpx.Timeout(timeout_s, connect=5.0),
            transport=transport,
        )

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self._http.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        attempt = 0
        while True:
            attempt += 1
            try:
                response = await self._http.request(method, path, **kwargs)
            except httpx.TransportError:
                if method != "GET" or attempt >= MAX_ATTEMPTS:
                    raise
                await asyncio.sleep(min(2.0**attempt, _MAX_WAIT_S))
                continue

            if attempt >= MAX_ATTEMPTS or not _should_retry(method, response):
                return response

            wait = _wait_seconds(response, attempt)
            logger.warning(
                "GitHub %s %s returned %d; retrying in %.1fs",
                method,
                path,
                response.status_code,
                wait,
            )
            await asyncio.sleep(wait)

    @staticmethod
    def _json_or_raise(response: httpx.Response) -> dict[str, Any]:
        if response.is_error:
            raise GitHubAPIError(response.status_code, _error_message(response))
        body = response.json()
        if not isinstance(body, dict):
            raise GitHubAPIError(response.status_code, "unexpected response shape")
        return cast(dict[str, Any], body)

    async def get_repo(self, owner: str, name: str) -> dict[str, Any] | None:
        response = await self._request("GET", f"/repos/{owner}/{name}")
        if response.status_code == 404:
            return None
        return self._json_or_raise(response)

    async def create_org_repo(
        self,
        org: str,
        name: str,
        *,
        private: bool = True,
    ) -> dict[str, Any]:
        response = await self._request(
            "POST",
            f"/orgs/{org}/repos",
            json={"name": name, "private": private, "auto_init": False},
        )
        return self._json_or_raise(response)
