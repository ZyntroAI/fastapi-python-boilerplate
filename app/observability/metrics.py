from __future__ import annotations
from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter


def setup_metrics(service_name: str, otlp_endpoint: str):
    reader = PeriodicExportingMetricReader(OTLPMetricExporter(endpoint=otlp_endpoint))
    provider = MeterProvider(metric_readers=[reader])
    metrics.set_meter_provider(provider)


meter = metrics.get_meter("zyntroai.runtime")

# Core runtime counters
task_created = meter.create_counter(
    "zyntroai.task.created",
    description="Total tasks created",
)
task_succeeded = meter.create_counter(
    "zyntroai.task.succeeded",
    description="Total tasks succeeded",
)
task_failed = meter.create_counter(
    "zyntroai.task.failed",
    description="Total tasks failed",
)
webhook_ingested = meter.create_counter(
    "zyntroai.webhook.ingested",
    description="Total webhooks ingested",
)
webhook_duplicate = meter.create_counter(
    "zyntroai.webhook.duplicate",
    description="Duplicate webhooks detected",
)
outbox_claimed = meter.create_counter(
    "zyntroai.outbox.claimed",
    description="Outbox messages claimed by workers",
)
outbox_dead_letter = meter.create_counter(
    "zyntroai.outbox.dead_letter",
    description="Outbox messages moved to dead‑letter",
)
reconciliation_job_created = meter.create_counter(
    "zyntroai.reconciliation.job.created",
    description="Reconciliation jobs created",
)
