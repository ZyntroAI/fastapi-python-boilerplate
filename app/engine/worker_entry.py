import asyncio
import logging

from app.config import settings
from app.engine.worker_service import run_worker
from app.engine.worker import Worker
from app.engine.repository import TaskRepository
from app.engine.approvals import ApprovalService
from app.gateway.registry import create_registry

logging.basicConfig(level=logging.INFO)

async def main():
    registry = create_registry()
    repository = TaskRepository()
    approval_service = ApprovalService()

    worker = Worker(registry, repository, approval_service)
    await run_worker(worker)

if __name__ == "__main__":
    asyncio.run(main())
