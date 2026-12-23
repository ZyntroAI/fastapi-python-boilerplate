from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class FederatedAgentRequest:
    request_id: str
    requesting_organization_id: str
    target_organization_id: str
    task_type: str
    anonymized_payload: Dict[str, Any]
    status: str  # pending_approval, approved, rejected, completed
