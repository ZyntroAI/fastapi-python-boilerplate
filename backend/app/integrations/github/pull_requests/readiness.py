import os

from .schemas import (
    CheckItem,
    ReviewItem,
    ReadinessResult,
    ReadinessStatus,
)

from .reviews import calculate_approvals


def evaluate_readiness(
    *,
    state: str,
    draft: bool,
    mergeable: bool | None,
    checks: list[CheckItem],
    reviews: list[ReviewItem],
    required_approvals: int | None = None,
    required_checks: list[str] | None = None,
) -> ReadinessResult:

    required_approvals = (
        required_approvals
        if required_approvals is not None
        else int(os.getenv("GITHUB_REQUIRED_APPROVALS", "1"))
    )

    if required_checks is None:
        required_checks = [
            name.strip()
            for name in os.getenv(
                "GITHUB_REQUIRED_CHECKS",
                "",
            ).split(",")
            if name.strip()
        ]

    blockers = []
    warnings = []
    failed_checks = []
    pending_checks = []

    approvals, changes_requested = calculate_approvals(
        reviews
    )

    check_map = {
        check.name.lower(): check
        for check in checks
    }

    # Pull request state

    if state != "open":
        blockers.append("Pull request is not open")

    if draft:
        blockers.append("Pull request is still a draft")

    if mergeable is False:
        blockers.append("GitHub reports merge conflicts")

    if mergeable is None:
        pending_checks.append("mergeability")

    # Review validation

    if changes_requested:
        blockers.append(
            "Changes requested by: "
            + ", ".join(changes_requested)
        )

    if approvals < required_approvals:
        warnings.append(
            f"Approval required: {required_approvals}, "
            f"received: {approvals}"
        )

    # Required check validation

    for required_name in required_checks:

        check = check_map.get(required_name.lower())

        if check is None:
            pending_checks.append(
                f"Missing check: {required_name}"
            )
            continue

        if check.status != "completed":
            pending_checks.append(required_name)
            continue

        if check.conclusion in (
            "failure",
            "timed_out",
            "cancelled",
            "action_required",
            "startup_failure",
            "stale",
        ):
            failed_checks.append(required_name)

        elif check.conclusion not in (
            "success",
            "neutral",
            "skipped",
        ):
            pending_checks.append(required_name)

    if failed_checks:
        blockers.append(
            "Failed checks: " + ", ".join(failed_checks)
        )

    # Final status

    if blockers:
        status = ReadinessStatus.BLOCKED

    elif pending_checks:
        status = ReadinessStatus.PENDING

    elif approvals < required_approvals:
        status = ReadinessStatus.PENDING

    else:
        status = ReadinessStatus.PASS

    return ReadinessResult(
        status=status,
        blockers=blockers,
        warnings=warnings,
        required_approvals=required_approvals,
        actual_approvals=approvals,
        required_checks=required_checks,
        failed_checks=failed_checks,
        pending_checks=pending_checks,
        unresolved_conversations=None,
    )
