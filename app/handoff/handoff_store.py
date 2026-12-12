from __future__ import annotations
import uuid
from dataclasses import dataclass
from typing import Dict, Optional
from app.handoff.handoff_package import HandoffPackage


@dataclass(frozen=True)
class StoredHandoff:
    handoff_id: str
    package: HandoffPackage
    status: str


class HandoffStore:
    def __init__(self):
        self.handoffs: Dict[str, StoredHandoff] = {}

    def create(self, package: HandoffPackage) -> str:
        handoff_id = str(uuid.uuid4())
        self.handoffs[handoff_id] = StoredHandoff(
            handoff_id=handoff_id,
            package=package,
            status="pending_receipt",
        )
        return handoff_id

    def mark_received(self, handoff_id: str):
        if handoff_id not in self.handoffs:
            return
        original = self.handoffs[handoff_id]
        self.handoffs[handoff_id] = StoredHandoff(
            handoff_id=original.handoff_id,
            package=original.package,
            status="received",
        )

    def get(self, handoff_id: str) -> Optional[StoredHandoff]:
        return self.handoffs.get(handoff_id)
