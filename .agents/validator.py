"""Core task-contract and policy validation using the Python standard library."""

from __future__ import annotations

import re
from typing import Any


TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")


def validate_task(task: Any, policy: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return {valid, errors}; never execute or mutate the supplied task."""
    errors: list[str] = []
    if not isinstance(task, dict):
        return {"valid": False, "errors": ["task must be an object"]}

    required = {"task_id", "task_type", "action", "input", "constraints", "metadata"}
    missing = sorted(required - task.keys())
    extra = sorted(task.keys() - required)
    if missing:
        errors.append(f"missing fields: {', '.join(missing)}")
    if extra:
        errors.append(f"unknown fields: {', '.join(extra)}")
    if errors:
        return {"valid": False, "errors": errors}

    task_id = task["task_id"]
    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id) or len(task_id) > 128:
        errors.append("task_id must match the allowed identifier format")

    input_data = task["input"]
    if not isinstance(input_data, dict):
        errors.append("input must be an object")
    elif len(input_data) > 100:
        errors.append("input contains too many properties")

    constraints = task["constraints"]
    if not isinstance(constraints, dict):
        errors.append("constraints must be an object")
        constraints = {}
    allowed_constraints = {"timeout_seconds", "max_retries", "required_keys", "max_text_chars"}
    if set(constraints) - allowed_constraints:
        errors.append("constraints contains unknown fields")
    timeout = constraints.get("timeout_seconds")
    retries = constraints.get("max_retries")
    if type(timeout) is not int or not 1 <= timeout <= 120:
        errors.append("timeout_seconds must be an integer from 1 to 120")
    if type(retries) is not int or not 0 <= retries <= 3:
        errors.append("max_retries must be an integer from 0 to 3")
    required_keys = constraints.get("required_keys", [])
    if not isinstance(required_keys, list) or any(not isinstance(k, str) or not k for k in required_keys):
        errors.append("required_keys must be an array of non-empty strings")
    if len(set(required_keys)) != len(required_keys) if isinstance(required_keys, list) and all(isinstance(k, str) for k in required_keys) else False:
        errors.append("required_keys must contain unique values")

    metadata = task["metadata"]
    if not isinstance(metadata, dict):
        errors.append("metadata must be an object")
    else:
        if set(metadata) - {"created_by", "version", "correlation_id"}:
            errors.append("metadata contains unknown fields")
        if not isinstance(metadata.get("created_by"), str) or not metadata.get("created_by"):
            errors.append("metadata.created_by is required")
        if metadata.get("version") != "1.0.0":
            errors.append("metadata.version must be 1.0.0")

    action = task["action"]
    task_type = task["task_type"]
    effective_policy = policy or {
        "allowed_actions": {
            "validate_payload": {"task_type": "validation"},
            "summarize_text": {"task_type": "text_processing"},
        },
        "limits": {"max_timeout_seconds": 120, "max_retries": 3,
                   "max_input_properties": 100, "max_text_chars": 20000},
    }
    allowed = effective_policy.get("allowed_actions", {})
    if action not in allowed:
        errors.append(f"action is not allowlisted: {action}")
    elif allowed[action].get("task_type") != task_type:
        errors.append("task_type does not match the action policy")

    limits = effective_policy.get("limits", {})
    if type(timeout) is int and timeout > limits.get("max_timeout_seconds", 120):
        errors.append("timeout_seconds exceeds policy limit")
    if type(retries) is int and retries > limits.get("max_retries", 3):
        errors.append("max_retries exceeds policy limit")
    if isinstance(input_data, dict) and len(input_data) > limits.get("max_input_properties", 100):
        errors.append("input exceeds policy property limit")
    max_chars = constraints.get("max_text_chars", 20000)
    if type(max_chars) is not int or not 1 <= max_chars <= limits.get("max_text_chars", 20000):
        errors.append("max_text_chars exceeds policy limit or is invalid")

    if action == "summarize_text" and isinstance(input_data, dict):
        if not isinstance(input_data.get("text"), str):
            errors.append("summarize_text requires input.text as a string")
    return {"valid": not errors, "errors": errors}
