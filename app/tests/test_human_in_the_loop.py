from app.human_loop.interactive_session import InteractiveSession
from app.human_loop.pause_resume_engine import PauseResumeEngine
from app.human_loop.human_intervention import create_intervention


def test_pause_running_task():
    session = InteractiveSession(
        task_id="task-001",
        session_status="running",
        current_memory_snapshot={},
        pending_sandbox_preview=None,
        interventions=[],
    )
    engine = PauseResumeEngine()
    result = engine.pause(session)
    assert result.success
    assert result.new_status == "paused"


def test_cannot_resume_already_running_task():
    session = InteractiveSession(
        task_id="task-002",
        session_status="running",
        current_memory_snapshot={},
        pending_sandbox_preview=None,
        interventions=[],
    )
    engine = PauseResumeEngine()
    result = engine.resume(session)
    assert not result.success


def test_create_human_intervention():
    intervention = create_intervention(
        reviewer_id="reviewer‑01",
        feedback="Double‑check the repository name before deleting",
        temporary_tool_permissions=[],
    )
    assert intervention.feedback == "Double‑check the repository name before deleting"
