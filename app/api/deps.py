from __future__ import annotations

from collections.abc import AsyncIterator
from uuid import UUID

from fastapi import Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config import Settings
from app.db.session import _validate_tenant_id, tenant_session
from app.hooks.registry import HookRegistry
from app.integrations.slack import SlackIntegration
from app.integrations.webhook_client import WebhookIntegration


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_session_factory(request: Request) -> async_sessionmaker[AsyncSession]:
    return request.app.state.session_factory


def get_hook_registry(request: Request) -> HookRegistry:
    return request.app.state.hook_registry


def get_slack_integration(request: Request) -> SlackIntegration | None:
    return getattr(request.app.state, "slack_integration", None)


def get_webhook_integration(request: Request) -> WebhookIntegration | None:
    return getattr(request.app.state, "webhook_integration", None)


def get_current_tenant_id(
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-Id"),
) -> UUID:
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
    validated = _validate_tenant_id(str(tenant_id))
    request.state.tenant_id = str(validated)
    settings: Settings = request.app.state.settings
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory

    async with tenant_session(session_factory, validated, settings=settings) as session:
        yield session
