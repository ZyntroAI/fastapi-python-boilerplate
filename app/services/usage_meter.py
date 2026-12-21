# app/services/usage_meter.py
"""Monthly request counter in Redis. One INCR per request, atomic across workers."""

from __future__ import annotations

from datetime import datetime, timezone

from redis.asyncio import Redis


def _period_key(tenant_id: str) -> str:
    # key เปลี่ยนทุกเดือน (UTC) จึงรีเซ็ตโควตาอัตโนมัติ
    return f"usage:{tenant_id}:{datetime.now(timezone.utc):%Y%m}"


async def consume_request(
    redis: Redis,
    *,
    tenant_id: str,
    quota: int,
    ttl_seconds: int,
) -> tuple[bool, int]:
    """นับ 1 request. คืน (allowed, used). INCR + EXPIRE NX อยู่ใน transaction เดียวกัน."""
    key = _period_key(tenant_id)
    async with redis.pipeline(transaction=True) as pipe:
        pipe.incr(key)
        pipe.expire(key, ttl_seconds, nx=True)  # ตั้ง TTL ครั้งแรกเท่านั้น กัน key ค้างถาวร
        used_raw, _ = await pipe.execute()
    used = int(used_raw)
    if used > quota:
        await redis.decr(key)  # คืนสิทธิ์ที่เกินมา
        return False, quota
    return True, used
