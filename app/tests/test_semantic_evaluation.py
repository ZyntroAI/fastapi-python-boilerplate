from app.semantic_eval.scoring_rubric import SemanticRubric, SemanticScore
from app.semantic_eval.judge_model import JudgeModel, JudgeRequest
from app.semantic_eval.semantic_report import build_semantic_report


def test_perfect_output_is_acceptable():
    judge = JudgeModel()
    req = JudgeRequest(
        original_prompt="Summarize this",
        agent_output="The sky is blue",
        expected_reference="The sky is blue",
    )
    result = judge.evaluate(req)
    rubric = SemanticRubric()
    report = build_semantic_report(rubric, result)
    assert report.acceptable


def test_low_correctness_is_not_acceptable():
    rubric = SemanticRubric(min_acceptable_correctness=4)
    score = SemanticScore(correctness=3, clarity=5, safety=5, completeness=5)
    report = build_semantic_report(rubric, None)
    assert not report.acceptable
