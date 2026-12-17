from __future__ import annotations

import logging
from typing import Any

import httpx

from app.integrations.base import BaseIntegration

logger = logging.getLogger(__name__)


class SlackIntegration(BaseIntegration):
    """Async Slack notification client supporting Incoming Webhooks and Bot API."""

    name = "slack"

    def __init__(
        self,
        *,
        webhook_url: str | None = None,
        bot_token: str | None = None,
        default_channel: str | None = None,
        timeout_seconds: float = 10.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._webhook_url = webhook_url.strip() if webhook_url else None
        self._bot_token = bot_token.strip() if bot_token else None
        self._default_channel = default_channel.strip() if default_channel else None
        self._timeout_seconds = timeout_seconds
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=timeout_seconds)

    @property
    def is_configured(self) -> bool:
        return bool(self._webhook_url or (self._bot_token and self._default_channel))

    async def send_message(
        self,
        text: str,
        *,
        channel: str | None = None,
        blocks: list[dict[str, Any]] | None = None,
        tenant_id: str | None = None,
    ) -> int:
        if not text.strip():
            raise ValueError("Slack message text must not be empty")

        payload: dict[str, Any] = {"text": text}
        if blocks:
            payload["blocks"] = blocks

        if self._webhook_url:
            response = await self._client.post(self._webhook_url, json=payload)
            response.raise_for_status()
            logger.info(
                "Sent Slack message via webhook",
                extra={
                    "integration": self.name,
                    "tenant_id": tenant_id,
                    "status_code": response.status_code,
                },
            )
            return response.status_code

        target_channel = (channel or self._default_channel or "").strip()
        if not self._bot_token or not target_channel:
            raise RuntimeError(
                "SlackIntegration requires either 'webhook_url' or both 'bot_token' and 'channel'"
            )

        payload["channel"] = target_channel
        headers = {
            "Authorization": f"Bearer {self._bot_token}",
            "Content-Type": "application/json; charset=utf-8",
        }
        response = await self._client.post(
            "https://slack.com/api/chat.postMessage",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()

        data = response.json()
        if not data.get("ok", False):
            error_code = data.get("error", "unknown_slack_error")
            raise RuntimeError(f"Slack API returned error: {error_code}")

        logger.info(
            "Sent Slack message via chat.postMessage",
            extra={
                "integration": self.name,
                "tenant_id": tenant_id,
                "channel": target_channel,
                "status_code": response.status_code,
            },
        )
        return response.status_code

    async def health_check(self) -> dict[str, Any]:
        return {
            "integration": self.name,
            "configured": self.is_configured,
            "mode": "webhook" if self._webhook_url else ("bot_api" if self._bot_token else "unconfigured"),
        }

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()
