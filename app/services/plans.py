# app/services/plans.py
"""Plan rules. Numbers come from Settings (config-driven); this module holds only the logic."""

from __future__ import annotations

from app.config import Settings

FREE_PLAN = "free"
ACTIVE_STATUSES: frozenset[str] = frozenset({"active", "trialing"})


def monthly_quota(settings: Settings, plan: str) -> int:
    quotas = {
        "free": settings.quota_free,
        "pro": settings.quota_pro,
        "business": settings.quota_business,
    }
    return quotas.get(plan, settings.quota_free)


def effective_plan(stored_plan: str, status: str | None) -> str:
    """subscription ที่ไม่ active จะตกลงเป็น free เสมอ (fail-closed)"""
    return stored_plan if status in ACTIVE_STATUSES else FREE_PLAN


def price_id_for_plan(settings: Settings, plan: str) -> str | None:
    return {"pro": settings.stripe_price_pro, "business": settings.stripe_price_business}.get(plan)


def paid_plan_for_price(settings: Settings, price_id: str) -> str | None:
    if settings.stripe_price_pro and price_id == settings.stripe_price_pro:
        return "pro"
    if settings.stripe_price_business and price_id == settings.stripe_price_business:
        return "business"
    return None
