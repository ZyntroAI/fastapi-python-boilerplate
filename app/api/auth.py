from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.api.deps import get_current_tenant_id, get_hook_registry
from app.hooks.events import HookEvent
from app.hooks.registry import HookRegistry

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/session")
async def create_session(
    request: Request,
    tenant_id: UUID = Depends(get_current_tenant_id),
    hook_registry: HookRegistry = Depends(get_hook_registry),
) -> dict[str, Any]:
    await hook_registry.emit(
        HookEvent.SECURITY_ALERT,
        {
            "tenant_id": str(tenant_id),
            "event_type": "auth.session_created",
            "severity": "low",
            "notify": False,
            "session_factory": request.app.state.session_factory,
        },
    )
    return {
        "status": "ok",
        "tenant_id": str(tenant_id),
    }
