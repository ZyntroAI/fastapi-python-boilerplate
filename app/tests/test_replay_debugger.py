from app.debugger.replay_session import ReplayFrame, create_replay_session
from app.debugger.step_engine import StepEngine


def test_step_forward_and_backward():
    frames = [
        ReplayFrame(0, "task_start", {}, {}, None),
        ReplayFrame(1, "tool_call", {}, {}, None),
        ReplayFrame(2, "task_complete", {}, {}, None),
    ]
    session = create_replay_session("task-001", frames)
    engine = StepEngine(session)

    forward = engine.step_forward()
    assert forward.new_index == 1

    backward = engine.step_backward()
    assert backward.new_index == 0


def test_cannot_step_past_end():
    frames = [ReplayFrame(0, "task_start", {}, {}, None)]
    session = create_replay_session("task-002", frames)
    engine = StepEngine(session)
    result = engine.step_forward()
    assert result.at_end
