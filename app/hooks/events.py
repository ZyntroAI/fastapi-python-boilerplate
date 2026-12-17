from __future__ import annotations

from enum import StrEnum


class HookEvent(StrEnum):
    """Canonical hook event names across the application."""

    BACKEND_GENERATE = "backend-generate"
    CHAT_SUMMARY = "chat-summary"
    SECURITY_ALERT = "security-alert"
    TASK_CREATED = "task-created"
