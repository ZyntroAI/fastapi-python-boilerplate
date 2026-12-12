from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field


class TaskSubmitRequest(BaseModel):
    tool_name: str = Field(..., min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str | None = Field(default=None, max_length=255)
    max_attempts: int = Field(default=5, ge=1, le=20)


class TaskResponse(BaseModel):
    task_id: UUID
    status: str
    idempotency_key: str | None = None


class ApprovalResponse(BaseModel):
    approval_id: UUID
    status: str
    approved_at: datetime


class AuthContext(BaseModel):
    tenant_id: str
    actor_id: str


async def get_auth_context(
    x_tenant_id: str = Header(..., alias="X-Tenant-Id"),
    x_actor_id: str = Header(default="system", alias="X-Actor-Id"),
) -> AuthContext:
    return AuthContext(tenant_id=x_tenant_id, actor_id=x_actor_id)


router = APIRouter(prefix="/v1", dependencies=[Depends(get_auth_context)])


@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_202_ACCEPTED)
async def submit_task(
    payload: TaskSubmitRequest,
    auth: AuthContext = Depends(get_auth_context),
) -> TaskResponse:
    # In app.engine.task_service: check existing (tenant_id, idempotency_key)
    # and atomically insert task + outbox record in one DB transaction.
    return TaskResponse(
        task_id=uuid4(),
        status="queued",
        idempotency_key=payload.idempotency_key,
    )


@router.post("/approvals/{approval_id}/approve", response_model=ApprovalResponse)
async def approve_request(
    approval_id: UUID,
    auth: AuthContext = Depends(get_auth_context),
) -> ApprovalResponse:
    # Verify approval belongs to auth.tenant_id and transition waiting task state.
    if approval_id == UUID(int=0):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval not found")
    return ApprovalResponse(
        approval_id=approval_id,
        status="approved",
        approved_at=datetime.now(timezone.utc),
    )
