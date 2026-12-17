
## 📄 `app/tool_portal/request_reviewer.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from app.tool_portal.tool_request import ToolAccessRequest


@dataclass(frozen=True)
class ReviewDecision:
    new_status: str
    restriction_notes: Optional[str]


class ToolRequestReviewer:
    def approve(self) -> ReviewDecision:
        return ReviewDecision(new_status="approved", restriction_notes=None)

    def restrict(self, notes: str) -> ReviewDecision:
        return ReviewDecision(new_status="restricted", restriction_notes=notes)

    def reject(self, notes: str) -> ReviewDecision:
        return ReviewDecision(new_status="rejected", restriction_notes=notes)
