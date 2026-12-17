"""JWT bearer dependency (next step #1).

Install: pip install pyjwt
Env: JWT_SECRET, JWT_ALGORITHM (default HS256)

Usage in a route:
    from fastapi import APIRouter, Depends
    from middleware.auth import get_current_user

    router = APIRouter()

    @router.get("/me")
    async def me(user: dict = Depends(get_current_user)):
        return user
"""

from fastapi import HTTPException, Request

from config import settings

try:
    import jwt
except ImportError:  # pragma: no cover - optional dependency
    jwt = None


def _decode_token(token: str) -> dict:
    if jwt is None:
        raise HTTPException(status_code=500, detail="auth_dependency_not_installed")
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="invalid_or_expired_token") from exc


async def get_current_user(request: Request) -> dict:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing_bearer_token")

    token = header[len("Bearer "):].strip()
    payload = _decode_token(token)
    request.state.user = payload
    return payload
