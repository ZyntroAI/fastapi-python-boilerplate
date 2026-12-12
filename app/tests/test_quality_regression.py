from app.quality.event_journal import EventJournalStore
from app.quality.regression_generator import generate_regression_case
from app.quality.quality_dashboard import QualityMetrics


def test_event_journal_captures_execution():
    store = EventJournalStore()
    journal_id = store.create_journal(
        task_id="task-001",
        tenant_id="tenant-alpha",
        agent_family="research_agent",
        provider="manus",
    )
    store.append_event(journal_id, "tool_call", {"tool": "github.read"})
    store.mark_completed(journal_id)
    journal = store.journals[journal_id]
    assert len(journal["events"]) == 1
    assert journal["completed"]


def test_quality_snapshot():
    metrics = QualityMetrics()
    metrics.task_finished(True)
    metrics.task_finished(False)
    snapshot = metrics.snapshot()
    assert snapshot.total_tasks == 2
    assert snapshot.succeeded == 1
    assert snapshot.failed == 1
