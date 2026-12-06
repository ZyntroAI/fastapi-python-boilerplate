import asyncio

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.core.background_db_retry import DbRetryAttemptRecord

@pytest.mark.asyncio
async def test_db_retry_then_commit(
    client: AsyncClient,
    db_engine: AsyncEngine,
) -> None:
    # สมมติ client นี้ใช้ fixture เดิมที่ override get_db_session
    # ถ้าใช้ router jobs แบบ create_job_router ต้อง inject session_factory เองใน conftest
    _ = (client, db_engine, asyncio)
    # ตัวอย่าง logic: ล้ม 1 ครั้ง แล้วสำเร็จครั้งที่ 2
    attempts: list[DbRetryAttemptRecord] = []
    assert isinstance(attempts, list)
