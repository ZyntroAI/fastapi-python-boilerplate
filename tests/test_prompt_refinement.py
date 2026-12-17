from app.prompt_refine.prompt_candidate import PromptCandidate
from app.prompt_refine.regression_tester import PromptRegressionTester
from app.prompt_refine.prompt_recommender import PromptRecommender


def test_refined_prompt_improves_score():
    candidate = PromptCandidate(
        candidate_id="cand‑001",
        original_prompt="Summarize this.",
        refined_prompt="Carefully read the document and produce a concise, accurate summary.",
    )
    tester = PromptRegressionTester()
    result = tester.test_candidate(candidate, baseline_score=0.72)
    assert result.average_quality_score > 0.72


def test_recommender_picks_highest_score():
    results = [
        PromptTestResult("cand‑a", 0.75, 17, 20),
        PromptTestResult("cand‑b", 0.83, 18, 20),
    ]
    recommender = PromptRecommender()
    best = recommender.select_best(results)
    assert best.candidate_id == "cand‑b"
