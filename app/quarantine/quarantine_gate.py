from __future__ import annotations
from dataclasses import dataclass
from app.quarantine.quarantine_record import QuarantineRecord


@dataclass(frozen=True)
class QuarantineAccessDecision:
    allowed: bool
    message: str


class QuarantineGate:
    def check_task_execution(self, record: Optional[QuarantineRecord]) -> QuarantineAccessDecision:
        if record is not None and record.status == "quarantined":
            return QuarantineAccessDecision(
                allowed=False,
                message="task_is_quarantined_for_investigation",
            )
        return QuarantineAccessDecision(
            allowed=True,
            message="execution_allowed",
        )

    def check_investigator_access(
        self,
        record: QuarantineRecord,
        requesting_investigator_id: str,
    ) -> QuarantineAccessDecision:
        return QuarantineAccessDecision(
            allowed=True,
            message="investigator_access_granted",
        )
