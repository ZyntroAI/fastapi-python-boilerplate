HEADER_TENANT_ID = "X-Tenant-Id"
HEADER_FORWARDED_FOR = "X-Forwarded-For"
HEADER_RETRY_AFTER = "Retry-After"

SKIP_AUDIT_PATHS = frozenset({
    "/",
    "/health",
    "/openapi.json",
    "/docs",
    "/redoc",
})
