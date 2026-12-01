"""Reference wiring for main.py.

Drop the `app/middleware/` and `app/hooks/` folders into your boilerplate,
then register everything like this.
"""

from fastapi import FastAPI

from app.middleware import register_middleware, register_exception_handlers

app = FastAPI(title="fastapi-python-boilerplate")

# 1. Unified error envelope (replace the ad-hoc ErrorHandler.ts logic in Python)
register_exception_handlers(app)

# 2. Middleware stack: CORS -> security headers -> request id -> rate limit
#    -> hook signature verification -> access log
register_middleware(app)


@app.get("/health")
async def health():
    return {"status": "ok"}
