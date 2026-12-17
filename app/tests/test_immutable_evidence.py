from app.evidence.evidence_bundle import EvidenceBundle
from app.evidence.signer import sign_bundle, verify_bundle
from app.evidence.export_store import EvidenceExportStore


def test_bundle_signature_verification():
    payload = {"task_id": "task-001", "journal": [{"event": "start"}]}
    signed = sign_bundle(payload)
    assert verify_bundle(payload, signed.signature_sha256)
    payload["journal"].append({"event": "forged"})
    assert not verify_bundle(payload, signed.signature_sha256)


def test_evidence_export_store():
    store = EvidenceExportStore()
    bundle = EvidenceBundle(
        bundle_id="bnd‑001",
        task_id="task‑002",
        event_journal=[{"event": "start"}],
        memory_snapshots=[],
        sandbox_previews=[],
        human_interventions=[],
        approval_records=[],
        semantic_reports=[],
        created_at="2026‑12‑13T00:00:00Z",
    )
    export_id = store.export(bundle)
    stored = store.get(export_id)
    assert stored is not None
