
## 📄 `app/federated_benchmarks/benchmark_pool.py`
```python
from __future__ import annotations
from typing import Dict, List, Optional
from app.federated_benchmarks.anonymized_trace import AnonymizedBenchmarkTrace


class FederatedBenchmarkPool:
    def __init__(self):
        self.traces: Dict[str, AnonymizedBenchmarkTrace] = {}

    def contribute(self, trace: AnonymizedBenchmarkTrace):
        self.traces[trace.trace_id] = trace

    def get_all(self) -> List[AnonymizedBenchmarkTrace]:
        return list(self.traces.values())

    def get_by_task_type(self, task_type: str) -> List[AnonymizedBenchmarkTrace]:
        return [t for t in self.traces.values() if t.task_type == task_type]

    def get(self, trace_id: str) -> Optional[AnonymizedBenchmarkTrace]:
        return self.traces.get(trace_id)
