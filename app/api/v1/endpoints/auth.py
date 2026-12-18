# app/api/v1/endpoints/auth.py
from __future__ import annotations

import asyncio
from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.api.deps import (
    CurrentPrincipal,
    get_hook_registry,
    get_session_factory,
)
from app.api.rate_limit import rate_limit_by_ip
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.hooks.events import HookEvent
from app.hooks.registry import HookRegistry
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])

ACCESS_TOKEN_EXPIRE_MINUTES = 60


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_by_ip("auth_login", limit=10, window=60))],
)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    result = await db.execute(select(User).where(User.email == str(payload.email)))
    user = result.scalar_one_or_none()

    if user is None or not user.hashed_password or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # verify_password เป็น sync (bcrypt) — รันใน thread เพื่อไม่ให้บล็อก event loop
    password_ok = await asyncio.to_thread(
        verify_password, payload.password, user.hashed_password
    )
    if not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # fail-closed: app/models/user.py ยังไม่มีคอลัมน์ tenant_id
    # ห้ามออก token ที่ไม่มี tenant_id เพราะจะติด 401 ทุก protected route
    tenant_id = getattr(user, "tenant_id", None)
    if tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="User tenant_id is not configured",
        )

    expires_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    raw_roles = getattr(user, "roles", None) or ()
    raw_scopes = getattr(user, "scopes", None) or ()
    claims: dict[str, Any] = {
        "sub": str(user.id),
        "tenant_id": str(tenant_id),
        "roles": list(raw_roles),
        "scopes": list(raw_scopes),
    }

    try:
        access_token = create_access_token(data=claims, expires_delta=expires_delta)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    return TokenResponse(
        access_token=access_token,
        expires_in=int(expires_delta.total_seconds()),
    )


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
