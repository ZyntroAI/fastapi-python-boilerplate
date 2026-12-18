[span_34](start_span)[span_34](end_span)[span_36](start_span)[span_36](end_span)import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fast[span_32](start_span)[span_32](end_span)api.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

SECRET_KEY = os.environ["SECRET_KEY"]  # สร้างด้วย: openssl rand -hex 32
ALGORITHM = "HS256"
ISSUER = "my-fastapi-app"
AUDIENCE = "my-web-client"

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(subject: str, expires_minutes: int = 30) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> str:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
        username = payload.get("sub")
        if not isinstance(username, str) or not username:
            raise credentials_error
        return username
    except jwt.PyJWTError:
        raise credentials_error
