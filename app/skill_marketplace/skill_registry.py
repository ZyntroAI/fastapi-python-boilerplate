
## 📄 `app/skill_marketplace/skill_registry.py`
```python
from __future__ import annotations
from typing import Dict, Optional
from app.skill_marketplace.skill_definition import SkillDefinition


class SkillRegistry:
    def __init__(self):
        self.skills: Dict[str, SkillDefinition] = {}

    def publish(self, skill: SkillDefinition):
        self.skills[f"{skill.skill_id}@{skill.version}"] = skill

    def get(self, skill_id: str, version: str) -> Optional[SkillDefinition]:
        return self.skills.get(f"{skill_id}@{version}")
