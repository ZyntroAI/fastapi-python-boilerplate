"""Minimal Prometheus metrics endpoint (next step #5).

Install: pip install prometheus_client
Mount: setup_metrics(app)
The AccessLogMiddleware can record REQUESTS / LATENCY (see note at bottom).
"""

from fastapi import FastAPI, Response

try:
    from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
except ImportError:  # pragma: no cover
    Counter = None
    Histogram = None
    generate_latest = None
    CONTENT_TYPE_LATEST = "text/plain; version=0.0.4; charset=utf-8"

REQUESTS = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "path", "status"]
)
LATENCY = Histogram(
    "http_request_duration_seconds", "Request latency in seconds", ["method", "path"]
)


def setup_metrics(app: FastAPI) -> None:
    @app.get("/metrics", include_in_schema=False)
    async def metrics() -> Response:
        if generate_latest is None:
            return Response("prometheus_client not installed", media_type="text/plain")
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# Optional recording snippet to put inside AccessLogMiddleware.dispatch:
#
#   REQUESTS.labels(method=request.method, path=request.url.path,
#                    status=response.status_code).inc()
#   LATENCY.labels(method=request.method, path=request.url.path).observe(
#       elapsed_ms / 1000
#   )
