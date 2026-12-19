from backend.app.integrations.github.pull_requests.schemas import (
    ReviewItem,
)

from backend.app.integrations.github.pull_requests.reviews import (
    calculate_approvals,
)


def test_calculate_approvals():

    reviews = [
        ReviewItem(
            reviewer="alice",
            state="APPROVED",
        ),
        ReviewItem(
            reviewer="bob",
            state="APPROVED",
        ),
        ReviewItem(
            reviewer="alice",
            state="CHANGES_REQUESTED",
        ),
    ]

    approvals, changes_requested = calculate_approvals(
        reviews
    )

    assert approvals == 1
    assert changes_requested == ["alice"]


def test_latest_review_overrides_previous():

    reviews = [
        ReviewItem(
            reviewer="alice",
            state="CHANGES_REQUESTED",
        ),
        ReviewItem(
            reviewer="alice",
            state="APPROVED",
        ),
    ]

    approvals, changes_requested = calculate_approvals(
        reviews
    )

    assert approvals == 1
    assert changes_requested == []
