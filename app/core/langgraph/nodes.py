"""
Graph Nodes — Pure Functions: State → State
Node 1: Context Guard (40-60% + Re-Injection)
Node 2: LLM Call
Node 3: Post-Process / Output
"""
from __future__ import annotations

import inspect
from typing import Any

from app.core.context_guard import get_context_guard
from app.services.llm_service import call_llm


def context_guard_node(state: dict[str, Any]) -> dict[str, Any]:
    """FIRST NODE: Process messages through the 40-60% rule."""
    guard = get_context_guard()
    messages = state.get("messages") or []
    prev_guard = state.get("context_guard") or {}

    cleaned_messages = guard.process(messages)

    return {
        "messages": cleaned_messages,
        "context_guard": {
            **prev_guard,
            "status": guard.status(),
            "applied": len(cleaned_messages) < len(messages),
            "original_count": len(messages),
            "cleaned_count": len(cleaned_messages),
            "recompact_attempts": int(prev_guard.get("recompact_attempts", 0)),
        },
    }


async def llm_node(state: dict[str, Any]) -> dict[str, Any]:
    """SECOND NODE: Call LLM with guard-protected messages."""
    messages = state.get("messages") or []
    prev_meta = state.get("metadata") or {}

    try:
        result = call_llm(messages)
        response = await result if inspect.isawaitable(result) else result
    except Exception as exc:
        return {
            "response": None,
            "error": str(exc),
            "metadata": {
                **prev_meta,
                "llm_called": True,
                "input_message_count": len(messages),
            },
        }

    return {
        "response": response,
        "error": None,
        "metadata": {
            **prev_meta,
            "llm_called": True,
            "input_message_count": len(messages),
        },
    }


def output_node(state: dict[str, Any]) -> dict[str, Any]:
    """FINAL NODE: Format response + attach guard info."""
    return {
        "messages": state.get("messages") or [],
        "response": state.get("response"),
        "context_guard": state.get("context_guard") or {},
        "error": state.get("error"),
        "success": state.get("error") is None,
    }
