from .client import GitHubClient
from .schemas import CheckItem


async def get_pull_request_checks(
    client: GitHubClient,
    owner: str,
    repo: str,
    sha: str,
) -> list[CheckItem]:

    endpoint = (
        f"/repos/{owner}/{repo}/commits/{sha}/check-runs"
    )

    data = await client.get(
        endpoint,
        params={"per_page": 100},
    )

    results = []

    for item in data.get("check_runs", []):

        results.append(
            CheckItem(
                name=item.get("name", "unknown"),
                status=item.get("status", "unknown"),
                conclusion=item.get("conclusion"),
                details_url=item.get("html_url"),
            )
        )

    return results


async def get_commit_status(
    client: GitHubClient,
    owner: str,
    repo: str,
    sha: str,
) -> list[dict]:

    endpoint = (
        f"/repos/{owner}/{repo}/commits/{sha}/status"
    )

    data = await client.get(endpoint)

    return data.get("statuses", [])
