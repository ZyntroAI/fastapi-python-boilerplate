# app/workers/worker_heartbeat.py
from __future__ import annotations
import asyncio
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class WorkerRegistry:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def register(
        self,
        worker_name: str,
        hostname: str,
    ) -> str:
        worker_id = str(uuid.uuid4())
        now = utc_now()
        await self.session.execute(
            text("""
                INSERT INTO workers (
                    worker_id, worker_name, hostname, last_heartbeat, started_at
                ) VALUES (
                    :worker_id, :worker_name, :hostname, :now, :now
                )
            """),
            {
                "worker_id": worker_id,
                "worker_name": worker_name,
                "hostname": hostname,
                "now": now,
            },
        )
        await self.session.commit()
        return worker_id

    async def heartbeat(
        self,
        worker_id: str,
    ) -> None:
        now = utc_now()
        await self.session.execute(
            text("""
                UPDATE workers
                SET last_heartbeat = :now
                WHERE worker_id = :worker_id
            """),
            {
                "now": now,
                "worker_id": worker_id,
            },
        )
        await self.session.commit()


async def heartbeat_loop(
    registry: WorkerRegistry,
    worker_id: str,
    interval: int = 10,
):
    while True:
        await registry.heartbeat(worker_id)
        await asyncio.sleep(interval)
-- Worker registry table migration
CREATE TABLE IF NOT EXISTS workers (
    worker_id TEXT PRIMARY KEY,
    worker_name TEXT NOT NULL,
    hostname TEXT NOT NULL,
    last_heartbeat TEXT NOT NULL,
    started_at TEXT NOT NULL
);
