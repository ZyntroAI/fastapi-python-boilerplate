from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any, Optional


@dataclass(frozen=True)
class SkillDependency:
    skill_id: str
    minimum_version: str


@dataclass(frozen=True)
class SkillDefinition:
    skill_id: str
    name: str
    version: str
    description: str
    dependencies: List[SkillDependency]
    required_tools: List[str]
    evaluation_gate: Dict[str, Any]
