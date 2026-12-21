from __future__ import annotations
from typing import List, Dict
from app.observatory.anonymized_metric import AnonymizedPlatformMetric


class TrendAggregator:
    def __init__(self):
        self.metrics: Dict[str, List[AnonymizedPlatformMetric]] = {}

    def record(self, metric: AnonymizedPlatformMetric):
        if metric.metric_type not in self.metrics:
            self.metrics[metric.metric_type] = []
        self.metrics[metric.metric_type].append(metric)

    def get_all(self, metric_type: str) -> List[AnonymizedPlatformMetric]:
        return self.metrics.get(metric_type, [])
