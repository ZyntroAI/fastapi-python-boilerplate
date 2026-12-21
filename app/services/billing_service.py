# app/services/billing_service.py
from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from typing import Any

import stripe
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.core.exceptions import BillingConfigError, WebhookRejectedError
from app.models.billing import StripeWebhookEvent, Subscription
from app.services.plans import FREE_PLAN, paid_plan_for_price, price_id_for_plan

_SUBSCRIPTION_EVENTS: frozenset[str] = frozenset(
    {
        "customer.subscription.created",
        "customer.subscription.updated",
        "customer.subscription.deleted",
    }
)


def _api_key(settings: Settings) -> str:
    if not settings.stripe_secret_key:
        raise BillingConfigError("Billing is not configured")
    return settings.stripe_secret_key


async def _get_or_create_subscription(session: AsyncSession, tenant_id: str) -> Subscription:
    sub = await session.scalar(select(Subscription).where(Subscription.tenant_id == tenant_id))
    if sub is None:
        sub = Subscription(tenant_id=tenant_id)
        session.add(sub)
        await session.flush()
    return sub


async def create_checkout_session(
    session: AsyncSession,
    settings: Settings,
    *,
    tenant_id: str,
    email: str,
    plan: str,
) -> str:
    """สร้าง Stripe Customer (ครั้งแรกเท่านั้น) และ Checkout Session แล้วคืน URL ให้ client redirect"""
    api_key = _api_key(settings)
    price_id = price_id_for_plan(settings, plan)
    if not price_id:
        raise BillingConfigError(f"Plan '{plan}' has no Stripe price configured")

    sub = await _get_or_create_subscription(session, tenant_id)
    if sub.stripe_customer_id is None:
        # SDK เป็น sync -> ส่งไป thread เพื่อไม่บล็อก event loop
        customer = await asyncio.to_thread(
            stripe.Customer.create,
            api_key=api_key,
            email=email,
            metadata={"tenant_id": tenant_id},
        )
        sub.stripe_customer_id = customer.id
        await session.commit()

    checkout = await asyncio.to_thread(
        stripe.checkout.Session.create,
        api_key=api_key,
        mode="subscription",
        customer=sub.stripe_customer_id,
        line_items=[{"price": price_id, "quantity": 1}],
        client_reference_id=tenant_id,
        success_url=settings.billing_success_url,
        cancel_url=settings.billing_cancel_url,
        subscription_data={"metadata": {"tenant_id": tenant_id}},
    )
    if not checkout.url:
        raise BillingConfigError("Stripe did not return a checkout URL")
    return checkout.url


def _verify_event(payload: bytes, signature: str, secret: str) -> dict[str, Any]:
    try:
        # ตรวจ HMAC + timestamp tolerance (กัน replay)
        stripe.Webhook.construct_event(payload, signature, secret)
    except (ValueError, stripe.SignatureVerificationError) as exc:
        raise WebhookRejectedError("Invalid Stripe signature or payload") from exc
    # parse raw JSON ที่ผ่านการตรวจแล้ว: ไม่พึ่ง StripeObject ซึ่งรูปแบบเปลี่ยนตาม SDK version
    event: dict[str, Any] = json.loads(payload)
    return event


async def handle_webhook(
    session: AsyncSession,
    settings: Settings,
    *,
    payload: bytes,
    signature: str,
) -> None:
    if not settings.stripe_webhook_secret:
        raise BillingConfigError("Webhook secret is not configured")
    event = _verify_event(payload, signature, settings.stripe_webhook_secret)

    # Idempotency: บันทึก event id และอัปเดต subscription ใน transaction เดียวกัน
    # ถ้า logic พัง จะ rollback ทั้งคู่ และ Stripe ส่งซ้ำได้ตามปกติ
    session.add(StripeWebhookEvent(event_id=str(event["id"]), event_type=str(event["type"])))
    try:
        await session.flush()
    except IntegrityError:
        await session.rollback()  # เคยประมวลผลแล้ว
        return

    try:
        await _apply_event(session, settings, event)
        await session.commit()
    except Exception:
        await session.rollback()
        raise


async def _apply_event(session: AsyncSession, settings: Settings, event: dict[str, Any]) -> None:
    event_type = str(event["type"])
    obj: dict[str, Any] = event["data"]["object"]

    if event_type == "checkout.session.completed":
        tenant_id = obj.get("client_reference_id")
        if not tenant_id:
            return
        sub = await _get_or_create_subscription(session, str(tenant_id))
        sub.stripe_customer_id = obj.get("customer") or sub.stripe_customer_id
        sub.stripe_subscription_id = obj.get("subscription") or sub.stripe_subscription_id
        return

    if event_type in _SUBSCRIPTION_EVENTS:
        sub = await _find_subscription(session, obj)
        if sub is None:
            return  # ไม่รู้จัก customer นี้ ไม่สร้างข้อมูลเอง
        deleted = event_type.endswith(".deleted")
        price_id = _first_price_id(obj)
        sub.stripe_subscription_id = obj.get("id")
        sub.status = "canceled" if deleted else str(obj.get("status", "incomplete"))
        paid = paid_plan_for_price(settings, price_id) if price_id else None
        sub.plan = FREE_PLAN if deleted else (paid or FREE_PLAN)
        sub.current_period_end = _period_end(obj)


async def _find_subscription(session: AsyncSession, obj: dict[str, Any]) -> Subscription | None:
    conditions = []
    if obj.get("id"):
        conditions.append(Subscription.stripe_subscription_id == obj["id"])
    if obj.get("customer"):
        conditions.append(Subscription.stripe_customer_id == obj["customer"])
    tenant_id = (obj.get("metadata") or {}).get("tenant_id")
    if tenant_id:
        conditions.append(Subscription.tenant_id == tenant_id)
    if not conditions:
        return None
    return await session.scalar(select(Subscription).where(or_(*conditions)).limit(1))


def _first_price_id(obj: dict[str, Any]) -> str | None:
    items = ((obj.get("items") or {}).get("data")) or []
    if not items:
        return None
    return ((items[0].get("price") or {}).get("id")) or None


def _period_end(obj: dict[str, Any]) -> datetime | None:
    # Stripe API เวอร์ชันใหม่ย้าย current_period_end ไปไว้ที่ item จึงรองรับทั้งสองที่
    raw = obj.get("current_period_end")
    if raw is None:
        items = ((obj.get("items") or {}).get("data")) or []
        raw = items[0].get("current_period_end") if items else None
    if raw is None:
        return None
    return datetime.fromtimestamp(int(raw), tz=timezone.utc)
