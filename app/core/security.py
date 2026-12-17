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
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
