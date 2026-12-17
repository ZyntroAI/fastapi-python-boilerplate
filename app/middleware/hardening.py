"""Production hardening: TrustedHost + GZip (next step #5).

TrustedHost blocks Host-header attacks; GZip compresses large JSON responses.
Register after CORS (CORS must remain outermost).
"""

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from config import settings


def setup_hardening(app: FastAPI, minimum_gzip_size: int = 1000) -> None:
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=settings.trusted_host_list
    )
    app.add_middleware(GZipMiddleware, minimum_size=minimum_gzip_size)
