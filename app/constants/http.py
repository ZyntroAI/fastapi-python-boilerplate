from __future__ import annotations

from typing import Final

HEADER_TENANT_ID: Final = "X-Tenant-Id"
HEADER_FORWARDED_FOR: Final = "X-Forwarded-For"
HEADER_RETRY_AFTER: Final = "Retry-After"

SKIP_AUDIT_PATHS: Final = frozenset({
    "/",
    "/health",
    "/health/ready",
    "/openapi.json",
    "/docs",
    "/redoc",
})
