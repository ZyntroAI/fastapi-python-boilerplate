from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base application error mapped cleanly to HTTP responses."""

    status_code: int = 500
    error_type: str = "about:blank"
    title: str = "Internal Server Error"

    def __init__(
        self,
        detail: str,
        *,
        status_code: int | None = None,
        error_type: str | None = None,
        title: str | None = None,
        code: str | None = None,
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(detail)
        self.detail = detail
        if status_code is not None:
            self.status_code = status_code
        if error_type is not None:
            self.error_type = error_type
        if title is not None:
            self.title = title
        self.code = code or self.__class__.__name__
        self.extra = extra or {}


class TenantContextError(AppError):
    """Raised when tenant context is missing, malformed, or unauthorized."""

    status_code = 400
    error_type = "https://errors.zyntro.ai/tenant-context"
    title = "Invalid Tenant Context"


class HookExecutionError(AppError):
    """Raised when a fail-closed hook aborts execution."""

    status_code = 502
    error_type = "https://errors.zyntro.ai/hook-execution-failed"
    title = "Hook Execution Failed"

    def __init__(
        self,
        detail: str,
        *,
        event: str | None = None,
        hook_name: str | None = None,
        status_code: int = 502,
    ) -> None:
        extra: dict[str, Any] = {}
        if event:
            extra["event"] = event
        if hook_name:
            extra["hook_name"] = hook_name
        super().__init__(detail, status_code=status_code, extra=extra)
        self.event = event
        self.hook_name = hook_name


class ExternalIntegrationError(AppError):
    """Raised when an external service (Slack, Webhook, etc.) fails."""

    status_code = 502
    error_type = "https://errors.zyntro.ai/external-integration"
    title = "External Integration Error"


class NotFoundError(AppError):
    status_code = 404
    error_type = "https://errors.zyntro.ai/not-found"
    title = "Not Found"


class ConflictError(AppError):
    status_code = 409
    error_type = "https://errors.zyntro.ai/conflict"
    title = "Conflict"


class ApiKeyError(AppError):
    status_code = 401
    error_type = "https://errors.zyntro.ai/invalid-api-key"
    title = "Invalid API Key"


class QuotaExceededError(AppError):
    status_code = 429
    error_type = "https://errors.zyntro.ai/quota-exceeded"
    title = "Monthly Quota Exceeded"


class BillingConfigError(AppError):
    status_code = 503
    error_type = "https://errors.zyntro.ai/billing-not-configured"
    title = "Billing Not Configured"


class WebhookRejectedError(AppError):
    status_code = 400
    error_type = "https://errors.zyntro.ai/webhook-rejected"
    title = "Webhook Rejected"
