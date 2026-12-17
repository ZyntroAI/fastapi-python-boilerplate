from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel


class CanvasCreate(BaseModel):
    title: str
    description: Optional[str] = None
    context: Dict = {}


class CanvasUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    context: Optional[Dict] = None
    artifacts: Optional[Dict] = None


class CanvasResponse(BaseModel):
    id: int
    title: str
    status: str
    context: Dict
    artifacts: Dict
    change_log: List[Dict]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
