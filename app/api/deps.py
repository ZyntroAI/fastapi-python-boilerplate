from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Annotated
from uuid import UUID

import httpx
import jwt
from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth.principal import Principal
from app.config import Settings, get_settings
from app.db.session import _validate_tenant_id, tenant_session
from app.hooks.registry import HookRegistry
from app.integrations.slack import SlackIntegration
from app.integrations.webhook_client import WebhookIntegration
from app.services.claude_client import ClaudeClient

_bearer = HTTPBearer(auto_error=False)


def get_app_settings(request: Request) -> Settings:
    return getattr(request.app.state, "settings", None) or get_settings()


def get_session_factory(request: Request) -> async_sessionmaker[AsyncSession]:
    return request.app.state.session_factory


def get_hook_registry(request: Request) -> HookRegistry:
    return request.app.state.hook_registry


def get_slack_integration(request: Request) -> SlackIntegration | None:
    return getattr(request.app.state, "slack_integration", None)


def get_webhook_integration(request: Request) -> WebhookIntegration | None:
    return getattr(request.app.state, "webhook_integration", None)


def get_redis(request: Request) -> Redis | None:
    return getattr(request.app.state, "redis", None)


def get_http_client(request: Request) -> httpx.AsyncClient | None:
    return getattr(request.app.state, "http", None)


def get_anthropic_client(request: Request) -> ClaudeClient | None:
    return getattr(request.app.state, "anthropic", None)


def get_current_principal(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> Principal:
    # เช็กว่ามี token ก่อนเสมอ (401 เป็น client error ไม่ขึ้นกับสถานะ server)
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    settings = get_app_settings(request)
    if not settings.secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication secret is not configured",
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    sub = payload.get("sub")
    tenant_id = payload.get("tenant_id")
    if not sub or not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing required claims (sub, tenant_id)",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        validated_tenant = _validate_tenant_id(str(tenant_id))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid tenant_id claim",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    raw_roles = payload.get("roles") or ()
    roles = frozenset(str(r) for r in raw_roles) if isinstance(raw_roles, (list, tuple, set, frozenset)) else frozenset({str(raw_roles)})

    request.state.tenant_id = str(validated_tenant)
    return Principal(sub=str(sub), tenant_id=validated_tenant, roles=roles)


CurrentPrincipal = Annotated[Principal, Depends(get_current_principal)]


def require_roles(*required_roles: str) -> Callable[[Principal], Principal]:
    async def _checker(principal: CurrentPrincipal) -> Principal:
        if not all(role in principal.roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return principal

    return _checker


async def get_tenant_db(
    request: Request,
    principal: CurrentPrincipal,
) -> AsyncIterator[AsyncSession]:
    settings = get_app_settings(request)
    session_factory = get_session_factory(request)
    async with tenant_session(session_factory, principal.tenant_id, settings=settings) as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_tenant_db)]


def get_current_tenant_id(
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-Id"),
) -> UUID:
    # SECURITY: ใช้เฉพาะกับ route ที่ตรวจสอบสิทธิ์ tenant แยกแล้วเท่านั้น
    # route ใหม่ควรใช้ CurrentPrincipal.tenant_id แทนการเชื่อ header จาก client
    raw_tenant_id = getattr(request.state, "tenant_id", None) or x_tenant_id
    try:
        parsed = _validate_tenant_id(raw_tenant_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    request.state.tenant_id = str(parsed)
    return parsed


async def get_request_tenant_db(
    request: Request,
    tenant_id: UUID = Header(..., alias="X-Tenant-Id"),
) -> AsyncIterator[AsyncSession]:
    # SECURITY: ระวังการข้าม tenant — แนะนำให้ทยอยเปลี่ยน route ไปใช้ SessionDep แทน
    try:
        validated = _validate_tenant_id(str(tenant_id))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    request.state.tenant_id = str(validated)
    settings = get_app_settings(request)
    session_factory = get_session_factory(request)

    async with tenant_session(session_factory, validated, settings=settings) as session:
        yield session
