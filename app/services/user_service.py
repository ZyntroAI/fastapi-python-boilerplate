# app/services/user_service.py
from __future__ import annotations

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.user import User
from app.schemas.user import UserUpdate

_PRIVILEGED_FIELDS = frozenset({"is_active", "role", "roles", "tenant_id", "hashed_password"})


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    return await session.scalar(select(User).where(User.email == email.strip().lower()))


async def update_user(session: AsyncSession, user: User, data: UserUpdate) -> User:
    changes = data.model_dump(exclude_unset=True)
    for field in _PRIVILEGED_FIELDS:  # a generic PATCH must never set privileged fields
        changes.pop(field, None)
    if password := changes.pop("password", None):
        # bcrypt is CPU-bound: run it in a worker thread so the event loop stays responsive
        user.hashed_password = await asyncio.to_thread(get_password_hash, password)
    for field, value in changes.items():
        setattr(user, field, value)
    await session.commit()
    await session.refresh(user)
    return user
