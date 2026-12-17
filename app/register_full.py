"""Full production wiring combining the base package and extensions.

Stack (outermost -> innermost):
    CORS -> TrustedHost -> GZip -> SecurityHeaders -> RequestContext
    -> RedisRateLimit -> HookSignature -> AccessLog
Then attach exception handlers, metrics route, and Sentry.
"""

from fastapi import FastAPI

from config import settings
from logging_config import setup_logging
from middleware.hardening import setup_hardening
from middleware.metrics import setup_metrics
from middleware.sentry_hook import init_sentry, capture_exception

# Base package (middleware_suggestions/app/middleware) imports, for reference:
# from app.middleware import (
#     register_exception_handlers,
#     setup_cors,
#     SecurityHeadersMiddleware,
#     RequestContextMiddleware,
#     HookSignatureMiddleware,
#     AccessLogMiddleware,
# )
# from middleware.rate_limit_redis import RedisRateLimitMiddleware


def create_app() -> FastAPI:
    setup_logging()
    init_sentry()

    app = FastAPI(title="fastapi-python-boilerplate")

    # register_exception_handlers(app)  # base package; hook Sentry inside it
    #
    # Inside the unhandled-exception handler add:
    #   from middleware.sentry_hook import capture_exception
    #   capture_exception(exc)

    # ---- middleware (outer -> inner) ----
    # setup_cors(app)
    setup_hardening(app)
    # app.add_middleware(SecurityHeadersMiddleware)
    # app.add_middleware(RequestContextMiddleware)
    # app.add_middleware(RedisRateLimitMiddleware)
    # app.add_middleware(HookSignatureMiddleware)
    # app.add_middleware(AccessLogMiddleware)

    setup_metrics(app)

    # app.include_router(hooks_router)

    @app.get("/health")
    async def health():
        return {"status": "ok", "environment": settings.environment}

    return app


app = create_app()
