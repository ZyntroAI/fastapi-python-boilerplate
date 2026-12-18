from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.api.deps import (
    CurrentPrincipal,
    get_hook_registry,
    get_session_factory,
)
from app.hooks.events import HookEvent
from app.hooks.registry import HookRegistry

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/session")
async def create_session(
    principal: CurrentPrincipal,
    hook_registry: HookRegistry = Depends(get_hook_registry),
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
) -> dict[str, Any]:
    await hook_registry.emit(
        HookEvent.SECURITY_ALERT,
        {
            "tenant_id": str(principal.tenant_id),
            "event_type": "auth.session_created",
            "severity": "low",
            "notify": False,
            "session_factory": session_factory,
        },
    )
    return {
        "status": "ok",
        "tenant_id": str(principal.tenant_id),
    }
