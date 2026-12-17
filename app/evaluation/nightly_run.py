# app/evaluation/nightly_run.py
from __future__ import annotations
import yaml
from pathlib import Path
from typing import List, Dict, Any

from app.evaluation.evaluator import run_evaluation, EvalCase
from app.evaluation.thresholds import load_thresholds


def load_eval_cases(case_dir: str = "evals/test_cases") -> List[EvalCase]:
    cases: List[EvalCase] = []
    for file in Path(case_dir).glob("*.yaml"):
        with open(file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        cases.append(
            EvalCase(
                case_id=data["case_id"],
                category=data["category"],
                description=data["description"],
                events=data["events"],
                expected_state=data["expected_state"],
            )
        )
    return cases


def main():
    gates, categories = load_thresholds()
    cases = load_eval_cases()
    failures = []
    critical_failures = []

    for case in cases:
        result = run_evaluation(case)
        if not result.passed:
            failures.append(result)
            if result.critical:
                critical_failures.append(result)

    pass_rate = 1.0 - (len(failures) / len(cases)) if cases else 1.0

    print(f"Total: {len(cases)} | Passed: {len(cases) - len(failures)} | Failed: {len(failures)}")

    if pass_rate < gates.minimum_pass_rate:
        raise RuntimeError(f"Overall pass rate {pass_rate:.4f} below threshold {gates.minimum_pass_rate}")

    if len(critical_failures) > gates.maximum_critical_failures:
        raise RuntimeError(f"Critical failures {len(critical_failures)} exceed maximum allowed {gates.maximum_critical_failures}")


if __name__ == "__main__":
    main()
