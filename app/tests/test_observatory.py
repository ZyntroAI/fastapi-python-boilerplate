from app.observatory.anonymized_metric import AnonymizedPlatformMetric
from app.observatory.trend_aggregator import TrendAggregator
from app.observatory.health_report import HealthReporter


def test_record_anonymized_metric():
    aggregator = TrendAggregator()
    metric = AnonymizedPlatformMetric(
        metric_id="m‑001",
        metric_type="semantic_quality",
        value=0.81,
        count=120,
        recorded_at="2026‑12‑20T00:00:00Z",
    )
    aggregator.record(metric)
    assert len(aggregator.get_all("semantic_quality")) == 1


def test_generate_health_report():
    reporter = HealthReporter()
    metrics = []
    report = reporter.generate(metrics)
    assert report.average_semantic_quality > 0
