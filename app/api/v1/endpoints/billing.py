# app/api/v1/endpoints/billing.py
from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentPrincipal, get_app_settings
from app.core.exceptions import NotFoundError, WebhookRejectedError
from app.db.session import get_db
from app.models.user import User
from app.services import billing_service

router = APIRouter(prefix="/billing", tags=["billing"])


class CheckoutIn(BaseModel):
    plan: Literal["pro", "business"]


class CheckoutOut(BaseModel):
    checkout_url: str


@router.post("/checkout", response_model=CheckoutOut)
async def create_checkout(
    payload: CheckoutIn,
    request: Request,
    principal: CurrentPrincipal,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CheckoutOut:
    user = await db.get(User, principal.user_id)
    if user is None:
        raise NotFoundError("User not found")
    url = await billing_service.create_checkout_session(
        db,
        get_app_settings(request),
        tenant_id=str(principal.tenant_id),
        email=user.email,
        plan=payload.plan,
    )
    return CheckoutOut(checkout_url=url)


@router.post("/webhook", include_in_schema=False)
async def stripe_webhook(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    stripe_signature: Annotated[str | None, Header(alias="Stripe-Signature")] = None,
) -> dict[str, bool]:
    if not stripe_signature:
        raise WebhookRejectedError("Missing Stripe-Signature header")
    await billing_service.handle_webhook(
        db,
        get_app_settings(request),
        payload=await request.body(),  # ต้องเป็น raw bytes เท่านั้น ห้ามใช้ JSON parsed
        signature=stripe_signature,
    )
    return {"received": True}
