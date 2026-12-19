from .client import GitHubClient
from .schemas import ReviewItem


async def get_pull_request_reviews(
    client: GitHubClient,
    owner: str,
    repo: str,
    number: int,
) -> list[ReviewItem]:

    endpoint = (
        f"/repos/{owner}/{repo}/pulls/{number}/reviews"
    )

    data = await client.get_all(endpoint)

    reviews = []

    for item in data:
        user = item.get("user") or {}

        if not user.get("login"):
            continue

        reviews.append(
            ReviewItem(
                reviewer=user["login"],
                state=item.get("state", "PENDING"),
                submitted_at=item.get("submitted_at"),
            )
        )

    return reviews


def calculate_approvals(
    reviews: list[ReviewItem],
) -> tuple[int, list[str]]:

    latest_reviews = {}

    for review in reviews:

        latest_reviews[review.reviewer] = review.state

    approvals = sum(
        state == "APPROVED"
        for state in latest_reviews.values()
    )

    changes_requested = [
        reviewer
        for reviewer, state in latest_reviews.items()
        if state == "CHANGES_REQUESTED"
    ]

    return approvals, changes_requested
