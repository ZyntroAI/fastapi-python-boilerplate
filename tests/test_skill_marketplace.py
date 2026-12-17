from app.skill_marketplace.skill_definition import SkillDefinition, SkillDependency
from app.skill_marketplace.skill_registry import SkillRegistry
from app.skill_marketplace.skill_activation import SkillActivationStore
from app.skill_marketplace.skill_evaluator import SkillEvaluator


def test_publish_and_retrieve_skill():
    registry = SkillRegistry()
    skill = SkillDefinition(
        skill_id="skill-document-summary",
        name="Document Summarizer",
        version="v1.0.0",
        description="Produce concise document summaries",
        dependencies=[],
        required_tools=["knowledge.read"],
        evaluation_gate={},
    )
    registry.publish(skill)
    retrieved = registry.get("skill-document-summary", "v1.0.0")
    assert retrieved is not None


def test_tenant_activation_lifecycle():
    store = SkillActivationStore()
    act_id = store.request_activation("tenant‑alpha", "skill‑code‑review", "v1.0.0")
    act = store.get(act_id)
    assert act.status == "pending_review"
    store.set_status(act_id, "enabled")
    updated = store.get(act_id)
    assert updated.status == "enabled"


def test_skill_evaluator():
    evaluator = SkillEvaluator()
    skill = SkillDefinition("s1", "Test", "v1", "", [], ["tool.read"], {})
    result = evaluator.evaluate(skill)
    assert result.passed
