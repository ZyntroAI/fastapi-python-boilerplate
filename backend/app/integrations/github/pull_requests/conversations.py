from .client import GitHubClient
from .schemas import ConversationItem


async def get_pull_request_conversations(
    client: GitHubClient,
    owner: str,
    repo: str,
    number: int,
) -> list[ConversationItem]:

    endpoint = (
        f"/repos/{owner}/{repo}/issues/{number}/comments"
    )

    issue_comments = await client.get_all(endpoint)

    review_endpoint = (
        f"/repos/{owner}/{repo}/pulls/{number}/comments"
    )

    review_comments = await client.get_all(review_endpoint)

    results = []

    for item in issue_comments:

        user = item.get("user") or {}

        results.append(
            ConversationItem(
                id=item["id"],
                author=user.get("login", "unknown"),
                body=item.get("body") or "",
                created_at=item.get("created_at"),
                kind="issue_comment",
            )
        )

    for item in review_comments:

        user = item.get("user") or {}

        results.append(
            ConversationItem(
                id=item["id"],
                author=user.get("login", "unknown"),
                body=item.get("body") or "",
                created_at=item.get("created_at"),
                kind="review_comment",
                is_reply=item.get("in_reply_to_id") is not None,
            )
        )

    results.sort(
        key=lambda item: (
            item.created_at is not None,
            item.created_at or "",
        ),
        reverse=True,
    )

    return results
