from app.multimodal_orchestrator.modal_artifact import ModalArtifact
from app.multimodal_orchestrator.modal_router import ModalRouter
from app.multimodal_orchestrator.multimodal_evaluator import MultiModalEvaluator


def test_modal_routing_for_image():
    artifact = ModalArtifact(
        artifact_id="art‑001",
        modality="image",
        mime_type="image/png",
        storage_reference="s3://bucket/image‑001.png",
        preview_sandbox_reference=None,
    )
    router = ModalRouter()
    decision = router.route(artifact)
    assert decision.selected_provider == "vision‑provider"


def test_multimodal_evaluation():
    artifacts = [
        ModalArtifact("a1", "text", "text/plain", "ref‑1", None),
        ModalArtifact("a2", "image", "image/jpeg", "ref‑2", None),
    ]
    evaluator = MultiModalEvaluator()
    result = evaluator.evaluate(artifacts)
    assert result.overall_score > 0
