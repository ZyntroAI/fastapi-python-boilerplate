# app/api/api_key_auth.py
"""Dependency สำหรับ public API ที่คิดเงินตามการใช้งาน: X-API-Key -> plan -> quota -> นับ 1 request"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_app_settings, get_redis
from app.core.exceptions import ApiKeyError, QuotaExceededError
from app.db.session import get_db
from app.models.billing import Subscription
from app.services.api_key_service import KEY_PREFIX, ApiKeyService
from app.services.plans import FREE_PLAN, effective_plan, monthly_quota
from app.services.usage_meter import consume_request


@dataclass(frozen=True)
class MeteredTenant:
    tenant_id: str
    api_key_id: int
    plan: str
    quota: int
    used: int


async def require_metered_api_key(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> MeteredTenant:
    if not x_api_key or not x_api_key.startswith(KEY_PREFIX):
        raise ApiKeyError("Missing or malformed API key")

    key = await ApiKeyService(db).resolve(x_api_key)
    if key is None:
        raise ApiKeyError("Invalid or revoked API key")

    sub = await db.scalar(select(Subscription).where(Subscription.tenant_id == key.tenant_id))
    plan = effective_plan(sub.plan if sub else FREE_PLAN, sub.status if sub else None)

    settings = get_app_settings(request)
    quota = monthly_quota(settings, plan)

    redis = get_redis(request)
    if redis is None:  # fail-closed: ไม่มี Redis = ไม่นับ = ไม่ให้ใช้งานแบบคิดเงิน
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Usage metering is not configured",
        )
    try:
        allowed, used = await consume_request(
            redis,
            tenant_id=key.tenant_id,
            quota=quota,
            ttl_seconds=settings.usage_ttl_seconds,
        )
    except RedisError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Usage metering unavailable",
        ) from exc

    if not allowed:
        raise QuotaExceededError(f"Monthly quota of {quota} requests reached for plan '{plan}'")

    return MeteredTenant(
        tenant_id=key.tenant_id,
        api_key_id=key.id,
        plan=plan,
        quota=quota,
        used=used,
    )


MeteredTenantDep = Annotated[MeteredTenant, Depends(require_metered_api_key)]
