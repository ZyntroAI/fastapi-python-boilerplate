# app/core/security.py
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.config import Settings

_BCRYPT_MAX_BYTES = 72
_DUMMY_HASH = bcrypt.hashpw(b"unused", bcrypt.gensalt()).decode()  # equalizes the miss path
_ACCESS = "access"


async def hash_password(password: str) -> str:
    hashed = await asyncio.to_thread(bcrypt.hashpw, password.encode(), bcrypt.gensalt())
    return hashed.decode()


async def verify_password(password: str, hashed: str | None) -> bool:
    if len(password.encode()) > _BCRYPT_MAX_BYTES:
        return False
    ok = await asyncio.to_thread(
        bcrypt.checkpw, password.encode(), (hashed or _DUMMY_HASH).encode()
    )
    return ok and hashed is not None


def create_access_token(
    subject: str, settings: Settings, *, tenant_id: str, roles: list[str]
) -> str:
    now = datetime.now(timezone.utc)
    claims: dict[str, Any] = {
        "sub": subject,
        "typ": _ACCESS,
        "tid": tenant_id,
        "roles": roles,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(
        claims, settings.jwt_secret.get_secret_value(), algorithm=settings.jwt_algorithm
    )


def decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    claims = jwt.decode(
        token,
        settings.jwt_secret.get_secret_value(),
        algorithms=[settings.jwt_algorithm],  # pinned
        options={"require_sub": True, "require_iat": True, "require_exp": True},
    )
    if "tid" not in claims:
        raise JWTError("missing tenant claim")
    if claims.get("typ") != _ACCESS:
        raise JWTError("unexpected token type")
    return claims
