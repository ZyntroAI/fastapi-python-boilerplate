from app.root_cause.analyzer import FailureAnalyzer


def test_schema_failure_classification():
    journal = [
        {"event_type": "tool_call", "payload": {"message": "schema validation failed"}}
    ]
    analyzer = FailureAnalyzer()
    report = analyzer.analyze("task‑001", journal)
    assert report.classification.category == "tool_schema_error"
    assert report.classification.confidence >= 0.9


def test_permission_gap_classification():
    journal = [
        {"event_type": "gateway_decision", "payload": {"message": "permission denied"}}
    ]
    analyzer = FailureAnalyzer()
    report = analyzer.analyze("task‑002", journal)
    assert report.classification.category == "permission_gap"
