from __future__ import annotations

import hashlib
import hmac
import json
import logging
from typing import Any

import httpx

from app.integrations.base import BaseIntegration

logger = logging.getLogger(__name__)


class WebhookIntegration(BaseIntegration):
    """Async outbound webhook sender with optional HMAC-SHA256 signing."""

    name = "webhook"

    def __init__(
        self,
        *,
        timeout_seconds: float = 10.0,
        signing_secret: str | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._timeout_seconds = timeout_seconds
        self._signing_secret = signing_secret
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=timeout_seconds)

    def _sign(self, body_bytes: bytes) -> str | None:
        if not self._signing_secret:
            return None
        digest = hmac.new(
            self._signing_secret.encode("utf-8"),
            body_bytes,
            hashlib.sha256,
        ).hexdigest()
        return f"sha256={digest}"

    async def send_event(
        self,
        url: str,
        event: str,
        payload: dict[str, Any],
        *,
        tenant_id: str | None = None,
    ) -> int:
        envelope = {
            "event": event,
            "tenant_id": tenant_id,
            "payload": payload,
        }
        body_bytes = json.dumps(envelope, ensure_ascii=False, default=str).encode("utf-8")
        headers: dict[str, str] = {"Content-Type": "application/json"}

        signature = self._sign(body_bytes)
        if signature:
            headers["X-Signature-256"] = signature
        if tenant_id:
            headers["X-Tenant-Id"] = tenant_id

        response = await self._client.post(url, content=body_bytes, headers=headers)
        response.raise_for_status()

        logger.info(
            "Dispatched webhook event",
            extra={
                "integration": self.name,
                "event": event,
                "tenant_id": tenant_id,
                "status_code": response.status_code,
            },
        )
        return response.status_code

    async def health_check(self) -> dict[str, Any]:
        return {
            "integration": self.name,
            "configured": True,
            "signing_enabled": bool(self._signing_secret),
        }

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()
