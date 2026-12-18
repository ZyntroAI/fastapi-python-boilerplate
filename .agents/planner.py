"""Create constrained Agent Task Contracts; this module does not execute tasks."""

from __future__ import annotations

from typing import Any
from uuid import uuid4


SUPPORTED_ACTIONS = {
    "validate_payload": "validation",
    "summarize_text": "text_processing",
}


class PlanningError(ValueError):
    """Raised when a request cannot be represented by a supported task."""


def create_task(
    action: str,
    task_input: dict[str, Any],
    *,
    created_by: str = "planner-agent",
    timeout_seconds: int = 30,
    max_retries: int = 0,
    required_keys: list[str] | None = None,
    max_text_chars: int = 20000,
    correlation_id: str | None = None,
) -> dict[str, Any]:
    """Build a task contract. Validation is performed separately by Validator."""
    if action not in SUPPORTED_ACTIONS:
        raise PlanningError(f"Unsupported action: {action}")
    if not isinstance(task_input, dict):
        raise PlanningError("task_input must be an object")

    task: dict[str, Any] = {
        "task_id": f"task-{uuid4()}",
        "task_type": SUPPORTED_ACTIONS[action],
        "action": action,
        "input": task_input,
        "constraints": {
            "timeout_seconds": timeout_seconds,
            "max_retries": max_retries,
        },
        "metadata": {
            "created_by": created_by,
            "version": "1.0.0",
        },
    }
    if required_keys is not None:
        task["constraints"]["required_keys"] = required_keys
    if action == "summarize_text":
        task["constraints"]["max_text_chars"] = max_text_chars
    if correlation_id:
        task["metadata"]["correlation_id"] = correlation_id
    return task
