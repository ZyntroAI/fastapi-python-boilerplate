from __future__ import annotations
from dataclasses import dataclass
from app.federated_network.federated_request import FederatedAgentRequest


@dataclass(frozen=True)
class FederatedAuditRecord:
    audit_id: str
    federated_request_id: str
    decision: str
    timestamp: str
