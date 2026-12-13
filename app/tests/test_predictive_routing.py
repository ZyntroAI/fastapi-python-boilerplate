from app.routing.provider_profile import ProviderProfile
from app.routing.scoring import calculate_route_score
from app.routing.router import PredictiveRouter


def test_composite_score_calculation():
    profile = ProviderProfile(
        provider_name="manus",
        task_type="research",
        success_rate=0.95,
        semantic_quality_avg=0.92,
        avg_latency_ms=8000,
        estimated_cost_per_task_usd=0.30,
    )
    score = calculate_route_score(profile)
    assert score.composite_score > 0


def test_router_selects_highest_composite():
    profiles = [
        ProviderProfile("provider‑a", "coding", 0.70, 0.65, 12000, 0.50),
        ProviderProfile("provider‑b", "coding", 0.94, 0.91, 7000, 0.35),
    ]
    router = PredictiveRouter()
    selected = router.select_best_provider("coding", profiles)
    assert selected.provider_name == "provider‑b"
