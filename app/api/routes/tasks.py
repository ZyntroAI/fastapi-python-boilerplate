"""
REST API — Asynchronous task submission.
Returns task_id immediately — NEVER blocks waiting for execution.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field

from app.runtime.models import Task, TaskStatus
from app.runtime.repo import TaskRepository

router = APIRouter(prefix="/v1/tasks", tags=["tasks"])
repo = TaskRepository()

# ─── Request/Response Schemas ──────────────────
class CreateTaskRequest(BaseModel):
    agent: str = "default"
    provider: str = "local"
    input: Dict[str, Any] = Field(default_factory=dict)
    idempotency_key: Optional[str] = None

class TaskResponse(BaseModel):
    id: UUID
    agent: str
    provider: str
    status: str
    input: Dict[str, Any]
    output: Optional[Dict[str, Any]] = None
    error_code: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0

class TaskEventResponse(BaseModel):
    id: UUID
    from_status: Optional[str]
    to_status: str
    reason: str
    created_at: datetime

# ─── Endpoints ────────────────────────────────
@router.post("", response_model=TaskResponse, status_code=201)
def create_task(
    request: CreateTaskRequest,
    x_idempotency_key: Optional[str] = Header(None),
) -> TaskResponse:
    """Create a task — returns immediately with task_id."""
    effective_key = request.idempotency_key or x_idempotency_key

    # Idempotency: return existing task if key exists
    if effective_key:
        existing = repo.find_by_idempotency_key(effective_key)
        if existing:
            return _task_response(existing)

    task = Task(
        agent=request.agent,
        provider=request.provider,
        input=request.input,
        idempotency_key=effective_key,
    )
    repo.save(task, reason="api_create")
    print(f"📋 Task created: {task.id}")
    return _task_response(task)

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: UUID) -> TaskResponse:
    task = repo.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return _task_response(task)

@router.get("/{task_id}/events", response_model=List[TaskEventResponse])
def get_task_events(task_id: UUID) -> List[TaskEventResponse]:
    task = repo.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    events = repo.get_events(task_id)
    return [
        TaskEventResponse(
            id=e.id,
            from_status=e.from_status.value if e.from_status else None,
            to_status=e.to_status.value,
            reason=e.reason,
            created_at=e.created_at,
        )
        for e in events
    ]

@router.post("/{task_id}/cancel", status_code=200)
def cancel_task(task_id: UUID) -> Dict[str, Any]:
    task = repo.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status in (TaskStatus.SUCCEEDED, TaskStatus.FAILED, TaskStatus.CANCELLED):
        raise HTTPException(status_code=400, detail=f"Cannot cancel task in state: {task.status}")

    from app.runtime.fsm import transition_task
    transition_task(task, TaskStatus.CANCELLED, "user_cancel")
    repo.save(task, reason="api_cancel")
    return {"task_id": str(task_id), "status": "cancelled"}

def _task_response(task: Task) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        agent=task.agent,
        provider=task.provider,
        status=task.status.value,
        input=task.input,
        output=task.output,
        error_code=task.error_code,
        created_at=task.created_at,
        started_at=task.started_at,
        completed_at=task.completed_at,
        retry_count=task.retry_count,
    )
