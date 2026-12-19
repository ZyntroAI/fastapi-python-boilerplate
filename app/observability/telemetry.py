# app/observability/telemetry.py
"""
OpenTelemetry integration — distributed tracing & metrics across Gateway → Worker → Provider.
Never put secrets, credentials, full prompts, or PII in span attributes.
"""
from __future__ import annotations

from opentelemetry import metrics, trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

__all__ = ["configure_telemetry", "shutdown_telemetry", "tracer", "meter"]

tracer: trace.Tracer = trace.get_tracer("zyntroai.runtime")
meter: metrics.Meter = metrics.get_meter("zyntroai.runtime")

_trace_provider: TracerProvider | None = None
_meter_provider: MeterProvider | None = None


def configure_telemetry(
    service_name: str = "zyntroai-manus-runtime",
    service_version: str = "1.5.0",
    environment: str = "unknown",
    otlp_endpoint: str | None = None,
    console_debug: bool = False,
    export_interval_millis: int = 60_000,
) -> None:
    """Initialize OpenTelemetry tracing and metrics once at app startup."""
    global _trace_provider, _meter_provider
    if _trace_provider is not None or _meter_provider is not None:
        return

    endpoint = (otlp_endpoint or "").strip()
    resource = Resource.create(
        {
            "service.name": service_name,
            "service.version": service_version,
            "deployment.environment": environment,
        }
    )

    # ─── Tracing ──────────────────────────────
    trace_provider = TracerProvider(resource=resource)
    if console_debug:
        trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    if endpoint:
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
            OTLPSpanExporter,
        )

        trace_provider.add_span_processor(
            BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint))
        )
    trace.set_tracer_provider(trace_provider)
    _trace_provider = trace_provider

    # ─── Metrics ──────────────────────────────
    metric_readers = []
    if console_debug:
        metric_readers.append(
            PeriodicExportingMetricReader(
                ConsoleMetricExporter(),
                export_interval_millis=export_interval_millis,
            )
        )
    if endpoint:
        from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import (
            OTLPMetricExporter,
        )

        metric_readers.append(
            PeriodicExportingMetricReader(
                OTLPMetricExporter(endpoint=endpoint),
                export_interval_millis=export_interval_millis,
            )
        )
    meter_provider = MeterProvider(resource=resource, metric_readers=metric_readers)
    metrics.set_meter_provider(meter_provider)
    _meter_provider = meter_provider


def shutdown_telemetry() -> None:
    """Flush buffered spans and metrics cleanly on application shutdown."""
    global _trace_provider, _meter_provider
    if _trace_provider is not None:
        _trace_provider.shutdown()
        _trace_provider = None
    if _meter_provider is not None:
        _meter_provider.shutdown()
        _meter_provider = None
