
## 📄 `app/human_loop/pause_resume_engine.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional
from app.human_loop.interactive_session import InteractiveSession, HumanIntervention


@dataclass(frozen=True)
class PauseResumeResult:
    success: bool
    new_status: str
    message: str


class PauseResumeEngine:
    def pause(self, session: InteractiveSession) -> PauseResumeResult:
        if session.session_status != "running":
            return PauseResumeResult(
                success=False,
                new_status=session.session_status,
                message="can_only_pause_running_session",
            )
        return PauseResumeResult(
            success=True,
            new_status="paused",
            message="task_paused_for_human_review",
        )

    def resume(self, session: InteractiveSession) -> PauseResumeResult:
        if session.session_status != "paused":
            return PauseResumeResult(
                success=False,
                new_status=session.session_status,
                message="can_only_resume_paused_session",
            )
        return PauseResumeResult(
            success=True,
            new_status="running",
            message="task_resumed_after_human_intervention",
        )
