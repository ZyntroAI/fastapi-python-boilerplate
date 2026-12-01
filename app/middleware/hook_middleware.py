"""Webhook / hook security for routes under `/hooks/**`.

Companion to the existing `hook-middleware.py` and the `app/hooks/` folder:
  * verifies HMAC-SHA256 signatures (timestamp + raw body)
  * rejects stale timestamps (replay protection)
  * preserves the raw body before any JSON parsing (signatures must use raw bytes)
  * exposes the parsed payload on `request.state.hook_payload` for the route handler

Expected headers (adjust names in constants below to match your provider):
    X-Hook-Timestamp    unix seconds
    X-Hook-Signature    hex HMAC-SHA256 of `f"{timestamp}." + raw_body`, key = secret

Env:
    HOOK_SECRET     shared secret used to sign outbound provider requests
"""

import hashlib
import hmac
import json
import os
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

HOOK_PATH_PREFIX = "/hooks/"
SIGNATURE_HEADER = "X-Hook-Signature"
TIMESTAMP_HEADER = "X-Hook-Timestamp"
MAX_SKEW_SECONDS = 300  # reject signatures older than 5 minutes


def _verify_signature(secret: str, timestamp: str, raw_body: bytes, signature: str) -> bool:
    signed_payload = timestamp.encode() + b"." + raw_body
    expected = hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()
    provided = (signature or "").lower()
    return hmac.compare_digest(expected, provided)


class HookSignatureMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if not request.url.path.startswith(HOOK_PATH_PREFIX):
            return await call_next(request)

        secret = os.getenv("HOOK_SECRET", "")
        if not secret:
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "code": "hook_not_configured",
                        "message": "HOOK_SECRET environment variable is not set.",
                    }
                },
            )

        raw_body = await request.body()
        timestamp = request.headers.get(TIMESTAMP_HEADER, "")
        signature = request.headers.get(SIGNATURE_HEADER, "")

        if timestamp:
            try:
                if abs(time.time() - int(timestamp)) > MAX_SKEW_SECONDS:
                    return JSONResponse(
                        status_code=401,
                        content={
                            "error": {
                                "code": "stale_timestamp",
                                "message": "Hook timestamp is outside the allowed window.",
                            }
                        },
                    )
            except ValueError:
                return JSONResponse(
                    status_code=401,
                    content={
                        "error": {"code": "invalid_timestamp", "message": "Invalid hook timestamp."}
                    },
                )

        if not _verify_signature(secret, timestamp, raw_body, signature):
            return JSONResponse(
                status_code=403,
                content={
                    "error": {
                        "code": "invalid_signature",
                        "message": "Hook signature verification failed.",
                    }
                },
            )

        try:
            request.state.hook_payload = json.loads(raw_body or b"{}")
        except json.JSONDecodeError:
            return JSONResponse(
                status_code=400,
                content={
                    "error": {"code": "invalid_json", "message": "Hook body must be valid JSON."}
                },
            )

        request.state.raw_body = raw_body
        return await call_next(request)
