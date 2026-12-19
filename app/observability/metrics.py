from __future__ import annotations

from opentelemetry import metrics
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource

_provider: MeterProvider | None = None


def setup_metrics(
    service_name: str,
    otlp_endpoint: str | None,
    *,
    export_interval_millis: int = 60_000,
) -> MeterProvider | None:
    """Initialize OTLP metrics once. No-op if endpoint is unset."""
    global _provider
    if _provider is not None:
        return _provider

    endpoint = (otlp_endpoint or "").strip()
    if not endpoint:
        return None

    resource = Resource.create({"service.name": service_name})
    exporter = OTLPMetricExporter(endpoint=endpoint)
    reader = PeriodicExportingMetricReader(
        exporter,
        export_interval_millis=export_interval_millis,
    )
    _provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(_provider)
    return _provider


def shutdown_metrics() -> None:
    """Flush buffered metrics and shut down the provider."""
    global _provider
    if _provider is not None:
        _provider.shutdown()
        _provider = None


meter = metrics.get_meter("zyntroai.runtime")

# Core runtime counters
task_created = meter.create_counter(
    "zyntroai.task.created",
    unit="1",
    description="Total tasks created",
)
task_succeeded = meter.create_counter(
    "zyntroai.task.succeeded",
    unit="1",
    description="Total tasks succeeded",
)
task_failed = meter.create_counter(
    "zyntroai.task.failed",
    unit="1",
    description="Total tasks failed",
)
webhook_ingested = meter.create_counter(
    "zyntroai.webhook.ingested",
    unit="1",
    description="Total webhooks ingested",
)
webhook_duplicate = meter.create_counter(
    "zyntroai.webhook.duplicate",
    unit="1",
    description="Duplicate webhooks detected",
)
outbox_claimed = meter.create_counter(
    "zyntroai.outbox.claimed",
    unit="1",
    description="Outbox messages claimed by workers",
)
outbox_dead_letter = meter.create_counter(
    "zyntroai.outbox.dead_letter",
    unit="1",
    description="Outbox messages moved to dead-letter",
)
reconciliation_job_created = meter.create_counter(
    "zyntroai.reconciliation.job.created",
    unit="1",
    description="Reconciliation jobs created",
)
