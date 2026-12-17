from __future__ import annotations
from dataclasses import dataclass
from app.handoff.handoff_package import HandoffPackage


@dataclass(frozen=True)
class HandoffDecision:
    allowed: bool
    message: str


class HandoffGate:
    def validate(self, package: HandoffPackage) -> HandoffDecision:
        if package.from_agent_id == package.to_agent_id:
            return HandoffDecision(
                allowed=False,
                message="cannot hand off to the same agent",
            )
        if not package.event_journal:
            return HandoffDecision(
                allowed=False,
                message="event journal cannot be empty",
            )
        return HandoffDecision(
            allowed=True,
            message="handoff_validated",
        )
