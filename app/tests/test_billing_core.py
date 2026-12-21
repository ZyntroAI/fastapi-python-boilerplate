# app/tests/test_billing_core.py
"""Unit tests for billing/metering core. ไม่ต้องใช้ PostgreSQL หรือ Stripe จริง."""

from __future__ import annotations

from typing import Any

import httpx
import pytest
from fastapi import Depends, FastAPI

from app.api.api_key_auth import MeteredTenant, require_metered_api_key
from app.api.exception_handlers import register_exception_handlers
from app.api.v1.api import api_router
from app.config import Settings
from app.services.plans import effective_plan, monthly_quota, paid_plan_for_price


def _settings(**overrides: Any) -> Settings:
    base: dict[str, Any] = {
        "stripe_price_pro": "price_pro_123",
        "stripe_price_business": "price_biz_456",
        "stripe_webhook_secret": "whsec_test",
        "stripe_secret_key": "sk_test_dummy",
    }
    base.update(overrides)
    return Settings(**base)


def test_monthly_quota_is_config_driven() -> None:
    s = _settings(quota_free=5, quota_pro=500, quota_business=5000)
    assert monthly_quota(s, "free") == 5
    assert monthly_quota(s, "pro") == 500
    assert monthly_quota(s, "business") == 5000
    assert monthly_quota(s, "unknown-plan") == 5  # unknown -> free (fail-closed)


def test_inactive_subscription_falls_back_to_free() -> None:
    assert effective_plan("pro", "active") == "pro"
    assert effective_plan("pro", "trialing") == "pro"
    assert effective_plan("pro", "past_due") == "free"
    assert effective_plan("pro", "canceled") == "free"
    assert effective_plan("pro", None) == "free"


def test_price_id_maps_to_plan_only_when_configured() -> None:
    s = _settings()
    assert paid_plan_for_price(s, "price_pro_123") == "pro"
    assert paid_plan_for_price(s, "price_biz_456") == "business"
    assert paid_plan_for_price(s, "price_unknown") is None
    unset = _settings(stripe_price_pro=None)
    assert paid_plan_for_price(unset, "") is None  # ค่าว่างต้องไม่ match ค่า None ที่ไม่ได้ตั้ง


@pytest.mark.asyncio
async def test_webhook_rejects_missing_or_forged_signature() -> None:
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(api_router, prefix="/api/v1")
    app.state.settings = _settings()
    from app.db.session import build_engine, build_sessionmaker

    settings = app.state.settings
    app.state.session_factory = build_sessionmaker(build_engine(settings))

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        no_sig = await client.post("/api/v1/billing/webhook", content=b"{}")
        assert no_sig.status_code == 400

        forged = await client.post(
            "/api/v1/billing/webhook",
            content=b'{"id":"evt_1","type":"customer.subscription.updated"}',
            headers={"Stripe-Signature": "t=1,v1=deadbeef"},
        )
        assert forged.status_code == 400
        assert forged.json()["code"] == "WebhookRejectedError"


@pytest.mark.asyncio
async def test_metered_route_requires_api_key() -> None:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/metered")
    async def metered(tenant: MeteredTenant = Depends(require_metered_api_key)) -> dict[str, str]:
        return {"tenant": tenant.tenant_id}

    from app.db.session import build_engine, build_sessionmaker

    app.state.settings = _settings()
    app.state.session_factory = build_sessionmaker(build_engine(app.state.settings))

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        missing = await client.get("/metered")
        assert missing.status_code == 401

        malformed = await client.get("/metered", headers={"X-API-Key": "not-a-real-key"})
        assert malformed.status_code == 401


@pytest.mark.asyncio
async def test_usage_meter_blocks_after_quota() -> None:
    fakeredis = pytest.importorskip("fakeredis.aioredis")
    from app.services.usage_meter import consume_request

    redis = fakeredis.FakeRedis(decode_responses=True)
    try:
        results = [
            await consume_request(redis, tenant_id="t-1", quota=2, ttl_seconds=3600)
            for _ in range(3)
        ]
        assert [allowed for allowed, _ in results] == [True, True, False]
        # tenant อื่นต้องมีโควตาแยกกัน
        allowed, _ = await consume_request(redis, tenant_id="t-2", quota=2, ttl_seconds=3600)
        assert allowed is True
    finally:
        await redis.aclose()
