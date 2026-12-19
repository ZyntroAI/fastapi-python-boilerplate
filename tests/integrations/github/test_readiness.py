from backend.app.integrations.github.pull_requests.schemas import (
    CheckItem,
    ReviewItem,
    ReadinessStatus,
)

from backend.app.integrations.github.pull_requests.readiness import (
    evaluate_readiness,
)


def test_readiness_pass():

    result = evaluate_readiness(
        state="open",
        draft=False,
        mergeable=True,
        checks=[
            CheckItem(
                name="ci",
                status="completed",
                conclusion="success",
            ),
        ],
        reviews=[
            ReviewItem(
                reviewer="reviewer1",
                state="APPROVED",
            ),
        ],
        required_approvals=1,
        required_checks=["ci"],
    )

    assert result.status == ReadinessStatus.PASS
    assert result.actual_approvals == 1
    assert result.blockers == []


def test_readiness_pending_approval():

    result = evaluate_readiness(
        state="open",
        draft=False,
        mergeable=True,
        checks=[],
        reviews=[],
        required_approvals=1,
        required_checks=[],
    )

    assert result.status == ReadinessStatus.PENDING


def test_readiness_failed_check():

    result = evaluate_readiness(
        state="open",
        draft=False,
        mergeable=True,
        checks=[
            CheckItem(
                name="ci",
                status="completed",
                conclusion="failure",
            ),
        ],
        reviews=[
            ReviewItem(
                reviewer="reviewer1",
                state="APPROVED",
            ),
        ],
        required_approvals=1,
        required_checks=["ci"],
    )

    assert result.status == ReadinessStatus.BLOCKED
    assert "ci" in result.failed_checks


def test_readiness_changes_requested():

    result = evaluate_readiness(
        state="open",
        draft=False,
        mergeable=True,
        checks=[],
        reviews=[
            ReviewItem(
                reviewer="reviewer1",
                state="CHANGES_REQUESTED",
            ),
        ],
        required_approvals=0,
        required_checks=[],
    )

    assert result.status == ReadinessStatus.BLOCKED


def test_readiness_draft():

    result = evaluate_readiness(
        state="open",
        draft=True,
        mergeable=True,
        checks=[],
        reviews=[],
        required_approvals=0,
        required_checks=[],
    )

    assert result.status == ReadinessStatus.BLOCKED
