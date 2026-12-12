from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any
from app.debugger.replay_session import ReplaySession


@dataclass(frozen=True)
class StepResult:
    new_index: int
    active_frame: ReplaySession | None
    at_beginning: bool
    at_end: bool


class StepEngine:
    def __init__(self, session: ReplaySession):
        self.session = session

    def step_forward(self) -> StepResult:
        if self.session.current_frame_index >= len(self.session.frames) - 1:
            return StepResult(
                new_index=self.session.current_frame_index,
                active_frame=None,
                at_beginning=False,
                at_end=True,
            )
        new_index = self.session.current_frame_index + 1
        updated = ReplaySession(
            session_id=self.session.session_id,
            task_id=self.session.task_id,
            frames=self.session.frames,
            current_frame_index=new_index,
        )
        self.session = updated
        return StepResult(
            new_index=new_index,
            active_frame=updated,
            at_beginning=False,
            at_end=False,
        )

    def step_backward(self) -> StepResult:
        if self.session.current_frame_index <= 0:
            return StepResult(
                new_index=0,
                active_frame=None,
                at_beginning=True,
                at_end=False,
            )
        new_index = self.session.current_frame_index - 1
        updated = ReplaySession(
            session_id=self.session.session_id,
            task_id=self.session.task_id,
            frames=self.session.frames,
            current_frame_index=new_index,
        )
        self.session = updated
        return StepResult(
            new_index=new_index,
            active_frame=updated,
            at_beginning=False,
            at_end=False,
        )

    def jump_to_frame(self, target_index: int) -> StepResult:
        clamped = max(0, min(target_index, len(self.session.frames) - 1))
        updated = ReplaySession(
            session_id=self.session.session_id,
            task_id=self.session.task_id,
            frames=self.session.frames,
            current_frame_index=clamped,
        )
        self.session = updated
        return StepResult(
            new_index=clamped,
            active_frame=updated,
            at_beginning=(clamped == 0),
            at_end=(clamped == len(self.session.frames) - 1),
        )
