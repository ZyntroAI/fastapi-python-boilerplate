from fastapi import FastAPI, Request
from app.observability import logger, tracer
from sentry_sdk.integrations.asgi import SentryAsgiMiddleware
import time
import sentry_sdk

sentry_sdk.init(
    dsn="YOUR_SENTRY_DSN",
    traces_sample_rate=1.0,
)

app = FastAPI()
app.add_middleware(SentryAsgiMiddleware)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    with tracer.start_as_current_span(f"{request.method} {request.url.path}"):
        response = await call_next(request)
        duration = round((time.time() - start_time) * 1000, 2)
        logger.info(
            "request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration,
            },
        )
    return response
