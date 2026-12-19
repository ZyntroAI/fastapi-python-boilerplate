import json
from pathlib import Path
from datetime import datetime, timezone

from backend.app.integrations.github.pull_requests.client import (
    GitHubClient,
)

from backend.app.integrations.github.pull_requests.overview import (
    get_pull_request_overview,
)


class PRReviewAgent:

    def __init__(
        self,
        output_dir: str = "reports/pull_requests",
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    async def execute(
        self,
        owner: str,
        repo: str,
        number: int,
    ) -> dict:

        async with GitHubClient() as client:

            overview = await get_pull_request_overview(
                client=client,
                owner=owner,
                repo=repo,
                number=number,
            )

        report = overview.model_dump(mode="json")

        report["agent"] = {
            "name": "PRReviewAgent",
            "version": "1.0.0",
            "executed_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        report["summary"] = {
            "status": overview.readiness.status.value,
            "blockers": len(
                overview.readiness.blockers
            ),
            "warnings": len(
                overview.readiness.warnings
            ),
            "failed_checks": len(
                overview.readiness.failed_checks
            ),
            "pending_checks": len(
                overview.readiness.pending_checks
            ),
        }

        report_path = (
            self.output_dir
            / f"{owner}-{repo}-pr-{number}.json"
        )

        report_path.write_text(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        return {
            "success": True,
            "status": overview.readiness.status.value,
            "report": str(report_path),
            "data": report,
        }


async def main():

    agent = PRReviewAgent()

    result = await agent.execute(
        owner="ZyntroAI",
        repo="new-crystalcastle",
        number=125,
    )

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
