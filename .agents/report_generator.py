"""Generate a portable JSON execution report from task outcomes and journal events."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def generate_report(
    outcomes: list[dict[str, Any]],
    *,
    journal_events: list[dict[str, Any]] | None = None,
    report_id: str = "agent-run",
) -> dict[str, Any]:
    """Create a summary report; an empty run is PENDING, not PASS."""
    statuses = [item.get("status", "PENDING") for item in outcomes]
    if not outcomes or any(status == "PENDING" for status in statuses):
        overall = "PENDING"
    elif any(status == "FAIL" for status in statuses):
        overall = "FAIL"
    elif all(status == "PASS" for status in statuses):
        overall = "PASS"
    else:
        overall = "PENDING"

    return {
        "report_id": report_id,
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": overall,
        "summary": {
            "total": len(outcomes),
            "passed": statuses.count("PASS"),
            "failed": statuses.count("FAIL"),
            "pending": statuses.count("PENDING"),
        },
        "outcomes": outcomes,
        "journal_event_count": len(journal_events or []),
    }


def write_report(report: dict[str, Any], path: str | Path) -> Path:
    """Write report JSON, creating parent directories as needed."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return destination
