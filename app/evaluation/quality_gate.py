from dataclasses import dataclass

@dataclass
class EvaluationResult:
    passed: bool
    reasons: list[str]

def evaluate_agent_result(result: dict) -> EvaluationResult:
    reasons = []
    status = result.get("status")

    if status != "succeeded":
        reasons.append(f"Status not succeeded: {status}")
    if not result.get("trace_id"):
        reasons.append("Missing trace_id")
    if not isinstance(result.get("output"), dict):
        reasons.append("Output must be a dictionary")

    return EvaluationResult(passed=len(reasons) == 0, reasons=reasons)
