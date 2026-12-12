
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class QualitySnapshot:
    total_tasks: int
    succeeded: int
    failed: int
    replay_determinism_pass_rate: float
    dead_letter_count: int


class QualityMetrics:
    def __init__(self):
        self.total_tasks = 0
        self.succeeded = 0
        self.failed = 0
        self.determinism_passes = 0
        self.determinism_runs = 0
        self.dead_letter_count = 0

    def task_finished(self, success: bool):
        self.total_tasks += 1
        if success:
            self.succeeded += 1
        else:
            self.failed += 1

    def replay_result(self, passed: bool):
        self.determinism_runs += 1
        if passed:
            self.determinism_passes += 1

    def dead_letter_incident(self):
        self.dead_letter_count += 1

    def snapshot(self) -> QualitySnapshot:
        replay_rate = self.determinism_passes / self.determinism_runs if self.determinism_runs > 0 else 1.0
        return QualitySnapshot(
            total_tasks=self.total_tasks,
            succeeded=self.succeeded,
            failed=self.failed,
            replay_determinism_pass_rate=replay_rate,
            dead_letter_count=self.dead_letter_count,
        )
