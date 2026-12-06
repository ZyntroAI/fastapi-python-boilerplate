# app/core/security.py
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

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


def create_access_token(subject: str, settings: Settings) -> str:
    now = datetime.now(timezone.utc)
    claims: dict[str, Any] = {
        "sub": subject,
        "typ": _ACCESS,
        "iat": now,
        "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(claims, settings.SECRET_KEY.get_secret_value(), algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    claims = jwt.decode(
        token,
        settings.SECRET_KEY.get_secret_value(),
        algorithms=[settings.JWT_ALGORITHM],  # pinned: never trust the token's own "alg"
        options={"require": ["sub", "iat", "exp"]},
    )
    if claims.get("typ") != _ACCESS:
        raise jwt.InvalidTokenError("unexpected token type")
    return claims