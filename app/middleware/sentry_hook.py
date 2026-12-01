"""Sentry init and exception capture (next step #8).

Install: pip install sentry-sdk
Call init_sentry() right after app creation; call capture_exception(exc)
inside the unhandled-exception handler so traces are reported while the JSON
envelope stays unchanged.
"""

from config import settings

try:
    import sentry_sdk
except ImportError:  # pragma: no cover
    sentry_sdk = None


def init_sentry() -> None:
    if sentry_sdk is None or not settings.sentry_dsn:
        return
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.environment,
        traces_sample_rate=0.1,
    )


def capture_exception(exc: Exception) -> None:
    if sentry_sdk is not None and settings.sentry_dsn:
        sentry_sdk.capture_exception(exc)
