"""
Conditional Routing — Decide Next Step Based on Guard Status
Flow:
  After Guard → IF Too Large (and retries left) → Compact First → Retry
             → IF Compacted / Safe → Proceed to LLM
"""
from __future__ import annotations

from typing import Any, Literal

RECOMPACT_THRESHOLD_PCT = 75.0
MAX_RECOMPACT_ATTEMPTS = 2


def _parse_usage_pct(raw: Any) -> float:
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return float(raw)
    if isinstance(raw, str):
        cleaned = raw.strip().rstrip("%").strip()
        try:
            return float(cleaned)
        except ValueError:
            return 0.0
    return 0.0


def after_guard_route(state: dict[str, Any]) -> Literal["llm_generate", "recompact"]:
    """Decision node returning the next graph node name."""
    guard_info = state.get("context_guard") or {}
    status_info = guard_info.get("status") or {}
    pct = _parse_usage_pct(status_info.get("usage", 0.0))
    attempts = int(guard_info.get("recompact_attempts", 0))

    if pct >= RECOMPACT_THRESHOLD_PCT and attempts < MAX_RECOMPACT_ATTEMPTS:
        return "recompact"
    return "llm_generate"
