"""Middleware registration for the FastAPI boilerplate.

Stack order (outermost -> innermost):
    1. CORS              (must be outermost so error responses carry CORS headers)
    2. SecurityHeaders   (adds hardening headers to every response)
    3. RequestContext    (assigns / propagates X-Request-ID via a context var)
    4. RateLimit         (per-IP sliding window, 429 when exceeded)
    5. HookSignature     (HMAC verification for /hooks/** webhook calls)
    6. AccessLog         (innermost: logs status + latency closest to the route)

Starlette makes the LAST `add_middleware` call the OUTERMOST layer, so the
stack below is applied in reverse to preserve the listed order.
"""

from fastapi import FastAPI

from .cors import setup_cors
from .security_headers import SecurityHeadersMiddleware
from .request_context import RequestContextMiddleware
from .rate_limit import RateLimitMiddleware
from .hook_middleware import HookSignatureMiddleware
from .access_log import AccessLogMiddleware
from .error_handler import register_exception_handlers


def register_middleware(app: FastAPI) -> None:
    # Listed outer -> inner; applied reversed so item 1 ends up outermost.
    stack = [
        lambda: setup_cors(app),
        lambda: app.add_middleware(SecurityHeadersMiddleware),
        lambda: app.add_middleware(RequestContextMiddleware),
        lambda: app.add_middleware(RateLimitMiddleware),
        lambda: app.add_middleware(HookSignatureMiddleware),
        lambda: app.add_middleware(AccessLogMiddleware),
    ]
    for setup in reversed(stack):
        setup()


__all__ = ["register_middleware", "register_exception_handlers"]
