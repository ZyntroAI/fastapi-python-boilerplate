"""Allowlist-only task executor. No shell, network, or dynamic code execution."""

from __future__ import annotations

from typing import Any, Callable

from validator import validate_task


class ExecutionError(RuntimeError):
    """Raised when a task is rejected or its handler fails."""


def _validate_payload(task_input: dict[str, Any], constraints: dict[str, Any]) -> dict[str, Any]:
    required = constraints.get("required_keys", [])
    missing = [key for key in required if key not in task_input]
    return {
        "valid": not missing,
        "missing_keys": missing,
        "checked_keys": len(task_input),
    }


def _summarize_text(task_input: dict[str, Any], constraints: dict[str, Any]) -> dict[str, Any]:
    text = task_input.get("text")
    if not isinstance(text, str):
        raise ExecutionError("input.text must be a string")
    limit = constraints.get("max_text_chars", 20000)
    if len(text) > limit:
        raise ExecutionError(f"Text exceeds max_text_chars ({limit})")
    excerpt_limit = min(500, limit)
    normalized = " ".join(text.split())
    excerpt = normalized[:excerpt_limit]
    if len(normalized) > excerpt_limit:
        excerpt += "…"
    return {"character_count": len(text), "excerpt": excerpt}


class Executor:
    """Executes only handlers explicitly registered in the local allowlist."""

    def __init__(
        self,
        *,
        handlers: dict[str, Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]] | None = None,
        policy: dict[str, Any] | None = None,
    ) -> None:
        self.handlers = handlers or {
            "validate_payload": _validate_payload,
            "summarize_text": _summarize_text,
        }
        self.policy = policy or {
            "allowed_actions": {
                "validate_payload": {"task_type": "validation"},
                "summarize_text": {"task_type": "text_processing"},
            },
            "limits": {
                "max_timeout_seconds": 120,
                "max_retries": 3,
                "max_input_properties": 100,
                "max_text_chars": 20000,
            },
        }

    def execute(self, task: dict[str, Any]) -> dict[str, Any]:
        """Validate, authorize, and execute one task."""
        validation = validate_task(task, self.policy)
        if not validation["valid"]:
            raise ExecutionError("; ".join(validation["errors"]))

        action = task["action"]
        handler = self.handlers.get(action)
        if handler is None or action not in self.policy.get("allowed_actions", {}):
            raise ExecutionError(f"Action is not allowlisted: {action}")

        result = handler(task["input"], task["constraints"])
        return {
            "task_id": task["task_id"],
            "status": "PASS",
            "action": action,
            "result": result,
        }
