from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import List


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def create_intervention(
    reviewer_id: str,
    feedback: str,
    temporary_tool_permissions: List[str],
) -> HumanIntervention:
    return HumanIntervention(
        intervention_id=str(uuid.uuid4()),
        reviewer_id=reviewer_id,
        feedback=feedback,
        temporary_tool_permissions=temporary_tool_permissions,
        created_at=utc_iso(),
    )
