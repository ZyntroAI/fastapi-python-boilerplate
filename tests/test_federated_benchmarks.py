from app.federated_benchmarks.anonymized_trace import AnonymizedBenchmarkTrace
from app.federated_benchmarks.benchmark_pool import FederatedBenchmarkPool
from app.federated_benchmarks.federated_evaluator import FederatedEvaluator


def test_contribute_to_benchmark_pool():
    pool = FederatedBenchmarkPool()
    trace = AnonymizedBenchmarkTrace(
        trace_id="tr‑001",
        task_type="code_generation",
        anonymized_journal={"steps": ["research", "draft"]},
        expected_behavior={"correctness": "functional"},
    )
    pool.contribute(trace)
    assert len(pool.get_all()) == 1


def test_filter_by_task_type():
    pool = FederatedBenchmarkPool()
    pool.contribute(AnonymizedBenchmarkTrace("tr‑a", "code_generation", {}, {}))
    pool.contribute(AnonymizedBenchmarkTrace("tr‑b", "document_summary", {}, {}))
    filtered = pool.get_by_task_type("code_generation")
    assert len(filtered) == 1


def test_federated_evaluator():
    evaluator = FederatedEvaluator()
    traces = [
        AnonymizedBenchmarkTrace("t1", "coding", {}, {}),
        AnonymizedBenchmarkTrace("t2", "coding", {}, {}),
    ]
    result = evaluator.run_benchmark(traces)
    assert result.total_cases == 2
