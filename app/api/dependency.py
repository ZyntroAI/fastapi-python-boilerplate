from fastapi import Request
from fastapi.security import APIKeyHeader

from .config import SettingsDep, get_settings
from .exceptions import AuthorizationError

api_key_header = APIKeyHeader(name=get_settings().API_KEY_NAME, auto_error=False)


async def verify_api_key(
    request: Request,
    settings: SettingsDep,
    api_key: str | None = None,
):
    """Dependency to verify API key for protected endpoints"""
    if settings.API_KEY is None or not settings.API_KEY.get_secret_value():
        # Bypass in dev if no key set
        if settings.DEBUG:
            return True
        raise AuthorizationError("API key not configured on server")

    if api_key != settings.API_KEY.get_secret_value():
        raise AuthorizationError()

    return True
