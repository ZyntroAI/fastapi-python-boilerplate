# app/api/v1/endpoints/signup.py
from __future__ import annotations

import asyncio
import uuid

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.rate_limit import rate_limit_by_ip
from app.core.exceptions import ConflictError
from app.core.security import get_password_hash
from app.db.session import get_db
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterIn(BaseModel):
    email: EmailStr
    # bcrypt รับได้สูงสุด 72 bytes จึงจำกัดความยาวไว้ที่นี่
    password: str = Field(min_length=12, max_length=72)


class RegisterOut(BaseModel):
    user_id: int
    tenant_id: str


@router.post(
    "/register",
    response_model=RegisterOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_by_ip("auth_register", limit=5, window=60))],
)
async def register(
    payload: RegisterIn,
    db: AsyncSession = Depends(get_db),
) -> RegisterOut:
    hashed = await asyncio.to_thread(get_password_hash, payload.password)
    user = User(
        email=str(payload.email).strip().lower(),
        hashed_password=hashed,
        is_active=True,
        tenant_id=str(uuid.uuid4()),  # SaaS: หนึ่ง signup = หนึ่ง tenant
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("Email already registered") from exc
    await db.refresh(user)
    return RegisterOut(user_id=user.id, tenant_id=user.tenant_id)
