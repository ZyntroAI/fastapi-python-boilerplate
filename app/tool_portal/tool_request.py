from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ToolAccessRequest:
    request_id: str
    tenant_id: str
    requesting_user_id: str
    tool_name: str
    justification: str
    status: str  # pending, approved, restricted, rejected
    restriction_notes: Optional[str]
