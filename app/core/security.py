# app/core/security.py
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from typing import Final

import jwt
from jwt import PyJWTError as JWTError  # re-export ให้ `except JWTError` ยังใช้ได้
from passlib.context import CryptContext

from app.config import get_settings

__all__ = [
    "JWTError",
    "create_access_token",
    "decode_access_token",
    "get_password_hash",
    "verify_password",
]

_ALLOWED_ALGORITHMS: Final[frozenset[str]] = frozenset({"HS256", "HS384", "HS512"})
_MIN_SECRET_BYTES: Final[int] = 32
_DEFAULT_TOKEN_TTL: Final[timedelta] = timedelta(minutes=15)
_REQUIRED_CLAIMS: Final[tuple[str, ...]] = ("exp", "iat", "sub")

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return _pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return _pwd_context.hash(password)


def _signing_config() -> tuple[str, str]:
    """คืนค่า (secret, algorithm) หรือ fail ทันที"""
    settings = get_settings()
    secret = settings.secret_key
    if not secret:
        raise RuntimeError("secret_key is not configured")
    if len(secret.encode("utf-8")) < _MIN_SECRET_BYTES:
        raise RuntimeError(f"secret_key must be at least {_MIN_SECRET_BYTES} bytes")
    algorithm = settings.algorithm
    if algorithm not in _ALLOWED_ALGORITHMS:
        raise RuntimeError(f"Unsupported JWT algorithm: {algorithm!r}")
    return secret, algorithm


def create_access_token(
    data: Mapping[str, object],
    expires_delta: timedelta | None = None,
) -> str:
    secret, algorithm = _signing_config()
    now = datetime.now(timezone.utc)
    claims: dict[str, object] = {
        **data,  # ไม่แก้ dict ของ caller
        "iat": int(now.timestamp()),
        "exp": int((now + (expires_delta or _DEFAULT_TOKEN_TTL)).timestamp()),
    }
    return jwt.encode(claims, secret, algorithm=algorithm)


def decode_access_token(token: str) -> dict[str, object]:
    secret, algorithm = _signing_config()
    payload: dict[str, object] = jwt.decode(
        token,
        secret,
        algorithms=[algorithm],
        options={"require": list(_REQUIRED_CLAIMS)},
    )
    return payload


# app/core/security.py

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from typing import Final

import jwt
from jwt import PyJWTError as JWTError
from passlib.context import CryptContext

from app.config import get_settings


__all__ = [
    "JWTError",
    "create_access_token",
    "decode_access_token",
    "get_password_hash",
    "verify_password",
]


_ALLOWED_ALGORITHMS: Final = frozenset({
    "HS256",
    "HS384",
    "HS512",
})

_MIN_SECRET_BYTES: Final = 32

_DEFAULT_TOKEN_TTL: Final = timedelta(minutes=15)

_MAX_TOKEN_TTL: Final = timedelta(hours=1)

_REQUIRED_CLAIMS: Final = (
    "exp",
    "iat",
    "sub",
)


_pwd_context = CryptContext(
    schemes=["argon2", "bcrypt"],
    deprecated=["bcrypt"],
)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return _pwd_context.verify(
        plain_password,
        hashed_password,
    )


def get_password_hash(
    password: str,
) -> str:
    return _pwd_context.hash(password)


def _signing_config() -> tuple[str, str]:

    settings = get_settings()

    secret = settings.secret_key

    if not secret:
        raise RuntimeError(
            "secret_key is not configured"
        )

    if len(secret.encode("utf-8")) < _MIN_SECRET_BYTES:
        raise RuntimeError(
            "secret_key must be at least 32 bytes"
        )

    algorithm = settings.algorithm

    if algorithm not in _ALLOWED_ALGORITHMS:
        raise RuntimeError(
            f"Unsupported JWT algorithm: {algorithm!r}"
        )

    return secret, algorithm


def create_access_token(
    data: Mapping[str, object],
    expires_delta: timedelta | None = None,
) -> str:

    secret, algorithm = _signing_config()

    ttl = (
        expires_delta
        if expires_delta is not None
        else _DEFAULT_TOKEN_TTL
    )

    if not timedelta(0) < ttl <= _MAX_TOKEN_TTL:
        raise ValueError(
            "Token TTL must be between 0 and 1 hour"
        )

    subject = data.get("sub")

    if not isinstance(subject, str) or not subject:
        raise ValueError(
            "JWT subject (sub) is required"
        )

    now = datetime.now(timezone.utc)

    claims: dict[str, object] = {
        **data,
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + ttl).timestamp()),
    }

    return jwt.encode(
        claims,
        secret,
        algorithm=algorithm,
    )


def decode_access_token(
    token: str,
) -> dict[str, object]:

    secret, algorithm = _signing_config()

    payload: dict[str, object] = jwt.decode(
        token,
        secret,
        algorithms=[algorithm],
        options={
            "require": list(_REQUIRED_CLAIMS),
        },
        leeway=5,
    )

    subject = payload.get("sub")

    if not isinstance(subject, str) or not subject:
        raise JWTError(
            "Invalid JWT subject"
        )

    return payload
