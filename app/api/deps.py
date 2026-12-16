# app/api/deps.py — the only authentication and authorization entry point
from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import SettingsDep
from app.core.security import decode_access_token
from app.db.session import get_session
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
TokenDep = Annotated[str, Depends(oauth2_scheme)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@dataclass(frozen=True, slots=True)
class Principal:
    user_id: int
    tenant_id: str
    roles: frozenset[str]


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_principal(token: TokenDep, session: SessionDep, settings: SettingsDep) -> Principal:
    try:
        claims = decode_access_token(token, settings)
        user_id = int(claims["sub"])
        tenant_id = str(claims["tid"])  # from the signed token only, never from a request header
        roles = frozenset(str(r) for r in claims.get("roles", []))
    except (JWTError, KeyError, TypeError, ValueError):
        raise _unauthorized() from None

    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise _unauthorized()
    return Principal(user_id=user.id, tenant_id=tenant_id, roles=roles)


CurrentPrincipal = Annotated[Principal, Depends(get_principal)]


def require_roles(*required: str) -> Callable[..., Awaitable[Principal]]:
    async def _check(principal: CurrentPrincipal) -> Principal:
        if not principal.roles.intersection(required):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions"
            )
        return principal

    return _check
