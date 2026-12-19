from .client import GitHubClient
from .schemas import TimelineItem


async def get_pull_request_timeline(
    client: GitHubClient,
    owner: str,
    repo: str,
    number: int,
) -> list[TimelineItem]:

    endpoint = (
        f"/repos/{owner}/{repo}/issues/{number}/timeline"
    )

    data = await client.get_all(endpoint)

    results = []

    for item in data:

        actor = item.get("actor") or {}

        results.append(
            TimelineItem(
                event=item.get("event", "unknown"),
                actor=actor.get("login"),
                created_at=item.get("created_at"),
            )
        )

    return results
