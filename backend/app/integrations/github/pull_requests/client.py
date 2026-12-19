from __future__ import annotations

import os
from typing import Any

import httpx


class GitHubAPIError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


class GitHubClient:
    def __init__(
        self,
        token: str | None = None,
        base_url: str | None = None,
    ):
        self.token = token or os.getenv("GITHUB_TOKEN")

        if not self.token:
            raise ValueError("GITHUB_TOKEN is required")

        self.base_url = (
            base_url
            or os.getenv(
                "GITHUB_API_URL",
                "https://api.github.com",
            )
        ).rstrip("/")

        self.api_version = os.getenv(
            "GITHUB_API_VERSION",
            "2026-03-10",
        )

        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(20.0),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": self.api_version,
            },
        )

    async def get(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> Any:

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        response = await self.client.get(
            url,
            params=params,
        )

        if response.is_error:
            raise GitHubAPIError(
                response.status_code,
                response.text[:1000],
            )

        return response.json()

    async def get_all(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:

        results = []
        query = dict(params or {})
        query["per_page"] = 100

        for page in range(1, 21):
            query["page"] = page

            data = await self.get(
                endpoint,
                params=query,
            )

            if not isinstance(data, list):
                raise GitHubAPIError(
                    502,
                    "Expected paginated list response",
                )

            results.extend(data)

            if len(data) < 100:
                break

        return results

    async def close(self):
        await self.client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.close()
