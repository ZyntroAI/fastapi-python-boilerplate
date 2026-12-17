from __future__ import annotations

import logging
from typing import Any

from app.hooks.base import BaseHook

logger = logging.getLogger(__name__)


class ChatSummaryHook(BaseHook):
    name = "chat-summary"

    async def execute(self, payload: dict[str, Any]) -> None:
        tenant_id = payload.get("tenant_id")
        session_id = payload.get("session_id") or payload.get("conversation_id")
        messages = payload.get("messages")
        message_count = len(messages) if isinstance(messages, list) else payload.get("message_count")

        logger.info(
            "Executing chat summary hook",
            extra={
                "hook_name": self.name,
                "tenant_id": tenant_id,
                "session_id": session_id,
                "message_count": message_count,
                "payload_keys": sorted(payload.keys()),
            },
        )
