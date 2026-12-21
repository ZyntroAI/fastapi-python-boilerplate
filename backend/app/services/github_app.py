
import time
import re
import jwt
import httpx

from typing import Any
from urllib.parse import quote


class GitHubAppClient:
    API_URL = "https://api.github.com"
    API_VERSION = "2026-03-10"

    def __init__(
        self,
        app_id: str,
        private_key: str,
    ):
        self.app_id = app_id
        self.private_key = private_key

    @staticmethod
    def _safe_path_segment(value: str, pattern: str, error_message: str) -> str:
        if re.fullmatch(pattern, value) is None:
            raise ValueError(error_message)
        return quote(value, safe="")

    def generate_jwt(self) -> str:
        now = int(time.time())

        payload = {
            "iat": now - 60,
            "exp": now + 540,
            "iss": self.app_id,
        }

        return jwt.encode(
            payload,
            self.private_key,
            algorithm="RS256",
        )

    async def create_installation_token(
        self,
        installation_id: int,
        repositories: list[str] | None = None,
        permissions: dict[str, str] | None = None,
    ) -> dict[str, Any]:

        if not isinstance(installation_id, int) or isinstance(installation_id, bool):
            raise ValueError("installation_id must be an integer")
        if installation_id <= 0:
            raise ValueError("installation_id must be a positive integer")

        installation_id_str = str(installation_id)
        if re.fullmatch(r"[1-9]\d*", installation_id_str) is None:
            raise ValueError("installation_id must contain only decimal digits")
        installation_id_segment = quote(installation_id_str, safe="")

        token = self.generate_jwt()

        payload: dict[str, Any] = {}

        if repositories:
            payload["repositories"] = repositories

        if permissions:
            payload["permissions"] = permissions

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": self.API_VERSION,
        }

        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{self.API_URL}/app/installations/"
                f"{installation_id_segment}/access_tokens",
                headers=headers,
                json=payload,
            )

            response.raise_for_status()
            return response.json()

    async def get_installation(
        self,
        owner: str,
        repo: str,
    ) -> dict[str, Any]:

        owner_segment = self._safe_path_segment(
            owner,
            r"(?!-)[A-Za-z0-9-]{1,39}(?<!-)",
            "owner must be a valid GitHub owner name",
        )
        repo_segment = self._safe_path_segment(
            repo,
            r"[A-Za-z0-9._-]{1,100}",
            "repo must be a valid GitHub repository name",
        )

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.generate_jwt()}",
            "X-GitHub-Api-Version": self.API_VERSION,
        }

        base_url = httpx.URL(self.API_URL)
        request_url = base_url.join(
            f"/repos/{owner_segment}/{repo_segment}/installation"
        )

        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                request_url,
                headers=headers,
            )

            response.raise_for_status()
            return response.json()
