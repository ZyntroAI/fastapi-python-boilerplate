# app/engine/state_machine.py
from enum import StrEnum

class TaskState(StrEnum):
    QUEUED = "queued"
    AWAITING_APPROVAL = "awaiting_approval"
    RUNNING = "running"
    RETRY_PENDING = "retry_pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"

TRANSITIONS: dict[TaskState, set[TaskState]] = {
    TaskState.QUEUED: {TaskState.RUNNING, TaskState.AWAITING_APPROVAL, TaskState.CANCELLED},
    TaskState.AWAITING_APPROVAL: {TaskState.QUEUED, TaskState.CANCELLED, TaskState.FAILED},
    TaskState.RUNNING: {TaskState.SUCCEEDED, TaskState.RETRY_PENDING, TaskState.FAILED, TaskState.UNKNOWN, TaskState.CANCELLED},
    TaskState.RETRY_PENDING: {TaskState.RUNNING, TaskState.FAILED, TaskState.CANCELLED},
    TaskState.UNKNOWN: {TaskState.QUEUED, TaskState.SUCCEEDED, TaskState.FAILED},
    TaskState.SUCCEEDED: set(),
    TaskState.FAILED: set(),
    TaskState.CANCELLED: set(),
}

def validate_transition(current: TaskState, target: TaskState) -> None:
    if target not in TRANSITIONS[current]:
        raise ValueError(f"Invalid transition: {current.value} → {target.value}")
