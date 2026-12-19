from datetime import datetime, timezone

from .client import GitHubClient
from .checks import get_pull_request_checks
from .reviews import get_pull_request_reviews
from .conversations import get_pull_request_conversations
from .timeline import get_pull_request_timeline
from .readiness import evaluate_readiness

from .schemas import PullRequestOverview


async def get_pull_request_overview(
    client: GitHubClient,
    owner: str,
    repo: str,
    number: int,
) -> PullRequestOverview:

    repository = f"{owner}/{repo}"

    endpoint = (
        f"/repos/{owner}/{repo}/pulls/{number}"
    )

    pr = await client.get(endpoint)

    if pr.get("number") != number:
        raise ValueError("Pull request number mismatch")

    head = pr.get("head") or {}
    base = pr.get("base") or {}

    head_repo = head.get("repo")

    if not head_repo:
        raise ValueError(
            "Pull request head repository is unavailable"
        )

    sha = head.get("sha")

    if not sha:
        raise ValueError("Pull request head SHA is missing")

    # Collect PR data

    checks = await get_pull_request_checks(
        client,
        owner,
        repo,
        sha,
    )

    reviews = await get_pull_request_reviews(
        client,
        owner,
        repo,
        number,
    )

    conversations = await get_pull_request_conversations(
        client,
        owner,
        repo,
        number,
    )

    timeline = await get_pull_request_timeline(
        client,
        owner,
        repo,
        number,
    )

    # Evaluate readiness

    readiness = evaluate_readiness(
        state=pr.get("state", "unknown"),
        draft=pr.get("draft", False),
        mergeable=pr.get("mergeable"),
        checks=checks,
        reviews=reviews,
    )

    user = pr.get("user") or {}

    return PullRequestOverview(
        repository=repository,
        number=number,
        title=pr.get("title", ""),
        state=pr.get("state", "unknown"),
        author=user.get("login", "unknown"),
        url=pr.get("html_url", ""),
        base_branch=base.get("ref", ""),
        head_branch=head.get("ref", ""),
        head_sha=sha,
        draft=pr.get("draft", False),
        mergeable=pr.get("mergeable"),
        checks=checks,
        reviews=reviews,
        conversations=conversations,
        timeline=timeline,
        readiness=readiness,
        generated_at=datetime.now(timezone.utc),
        metadata={
            "repository": repository,
            "pull_request_number": number,
            "head_repository": head_repo.get("full_name"),
        },
    )
