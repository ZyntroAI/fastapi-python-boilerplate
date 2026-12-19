from __future__ import annotations

import uuid
from collections.abc import Sequence
from dataclasses import dataclass

from app.data.utils import to_iso, utc_now


@dataclass(frozen=True)
class HumanIntervention:
    intervention_id: str
    reviewer_id: str
    feedback: str
    temporary_tool_permissions: tuple[str, ...]
    created_at: str


def create_intervention(
    reviewer_id: str,
    feedback: str,
    temporary_tool_permissions: Sequence[str] = (),
) -> HumanIntervention:
    clean_reviewer_id = reviewer_id.strip()
    if not clean_reviewer_id:
        raise ValueError("reviewer_id is required")

    return HumanIntervention(
        intervention_id=str(uuid.uuid4()),
        reviewer_id=clean_reviewer_id,
        feedback=feedback.strip(),
        temporary_tool_permissions=tuple(
            dict.fromkeys(p.strip() for p in temporary_tool_permissions if p.strip())
        ),
        created_at=to_iso(utc_now()),
    )
