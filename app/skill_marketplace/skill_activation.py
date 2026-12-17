from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Dict, Optional
from app.skill_marketplace.skill_definition import TenantSkillActivation


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class SkillActivationStore:
    def __init__(self):
        self.activations: Dict[str, TenantSkillActivation] = {}

    def request_activation(
        self,
        tenant_id: str,
        skill_id: str,
        skill_version: str,
    ) -> str:
        activation_id = str(uuid.uuid4())
        self.activations[activation_id] = TenantSkillActivation(
            activation_id=activation_id,
            tenant_id=tenant_id,
            skill_id=skill_id,
            skill_version=skill_version,
            status="pending_review",
            activated_at=utc_iso(),
        )
        return activation_id

    def set_status(self, activation_id: str, new_status: str):
        act = self.activations.get(activation_id)
        if act is None:
            return
        self.activations[activation_id] = TenantSkillActivation(
            activation_id=act.activation_id,
            tenant_id=act.tenant_id,
            skill_id=act.skill_id,
            skill_version=act.skill_version,
            status=new_status,
            activated_at=act.activated_at,
        )

    def get(self, activation_id: str) -> Optional[TenantSkillActivation]:
        return self.activations.get(activation_id)
