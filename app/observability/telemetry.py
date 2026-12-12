# app/observability/telemetry.py
"""
OpenTelemetry integration — distributed tracing across Gateway → Worker → Provider.
⚠️ Never put secrets, credentials, full prompts, or PII in span attributes.
"""
from typing import Optional
from opentelemetry import trace, metrics
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader, ConsoleMetricExporter

__all__ = ["configure_telemetry", "tracer", "meter"]

tracer: trace.Tracer = trace.get_tracer("zyntroai.runtime")
meter: metrics.Meter = metrics.get_meter("zyntroai.runtime")

def configure_telemetry(
    service_name: str = "zyntroai-manus-runtime",
    service_version: str = "1.5.0",
    otlp_endpoint: Optional[str] = None,
    console_debug: bool = False,
) -> None:
    """Initialize OpenTelemetry. Call once at app startup."""
    resource = Resource.create({
        "service.name": service_name,
        "service.version": service_version,
        "deployment.environment": "unknown",
    })

    # ─── Tracing ──────────────────────────────
    trace_provider = TracerProvider(resource=resource)
    if console_debug:
        trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    if otlp_endpoint:
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        trace_provider.add_span_processor(
            BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint))
        )
    trace.set_tracer_provider(trace_provider)

    # ─── Metrics ──────────────────────────────
    metric_readers = []
    if console_debug:
        metric_readers.append(PeriodicExportingMetricReader(ConsoleMetricExporter()))
    metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=metric_readers))
