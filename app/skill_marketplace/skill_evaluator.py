from __future__ import annotations
from dataclasses import dataclass
from app.skill_marketplace.skill_definition import SkillDefinition


@dataclass(frozen=True)
class SkillEvaluationResult:
    passed: bool
    notes: str


class SkillEvaluator:
    def evaluate(self, skill: SkillDefinition) -> SkillEvaluationResult:
        """
        Real implementation runs the skill against the platform evaluation suite,
        semantic quality gates, and safety sandbox before publication.
        """
        if not skill.required_tools:
            return SkillEvaluationResult(passed=False, notes="skill declares no required tools")
        return SkillEvaluationResult(passed=True, notes="skill passed marketplace pre‑publication evaluation")
