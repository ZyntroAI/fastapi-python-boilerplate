import hashlib
import json
import random
from typing import Any, Optional, Callable
from uuid import UUID

import redis.asyncio as redis
from pydantic import BaseModel


class CacheTTLConfig(BaseModel):
    public_short: int = 60
    public_medium: int = 300
    private_short: int = 120
    stale_revalidate: int = 60


class RedisCacheService:
    def __init__(
        self,
        redis_url: str,
        ttl_config: CacheTTLConfig = CacheTTLConfig(),
        jitter_max_seconds: int = 30,
    ):
        self.redis_url = redis_url
        self.ttl_config = ttl_config
        self.jitter_max_seconds = jitter_max_seconds
        self.redis_client: Optional[redis.Redis] = None

    async def connect(self):
        self.redis_client = redis.from_url(self.redis_url)

    async def close(self):
        if self.redis_client:
            await self.redis_client.close()

    @staticmethod
    def _build_cache_key(
        tenant_id: UUID,
        namespace: str,
        unique_identifier: str,
        user_id: Optional[UUID] = None,
    ) -> str:
        """
        Multi‑tenant cache key builder
        NEVER store raw PII inside key
        """
        base_key_parts = [f"tenant:{str(tenant_id)}"]
        if user_id:
            base_key_parts.append(f"user:{str(user_id)}")
        base_key_parts.append(namespace)
        hash_segment = hashlib.sha256(unique_identifier.encode("utf-8")).hexdigest()[:16]
        final_key = ":".join(base_key_parts) + ":" + hash_segment
        return final_key

    def _get_ttl_with_jitter(self, base_ttl: int) -> int:
        jitter = random.randint(0, self.jitter_max_seconds)
        return base_ttl + jitter

    async def get_cached_value(self, cache_key: str) -> Optional[dict[str, Any]]:
        if not self.redis_client:
            raise RuntimeError("Redis client not connected")
        raw_data = await self.redis_client.get(cache_key)
        if not raw_data:
            return None
        return json.loads(raw_data)

    async def set_cached_value(
        self,
        cache_key: str,
        payload: dict[str, Any],
        etag: str,
        base_ttl: int,
    ):
        if not self.redis_client:
            raise RuntimeError("Redis client not connected")
        wrapped_payload = {
            "payload": payload,
            "etag": etag
        }
        ttl = self._get_ttl_with_jitter(base_ttl)
        await self.redis_client.setex(
            cache_key,
            ttl,
            json.dumps(wrapped_payload)
        )

    async def invalidate_key(self, cache_key: str):
        if not self.redis_client:
            raise RuntimeError("Redis client not connected")
        await self.redis_client.delete(cache_key)

    async def invalidate_namespace_for_tenant(
        self,
        tenant_id: UUID,
        namespace: str
    ):
        """
        Use carefully! SCAN instead of KEYS for production
        """
        pattern = f"tenant:{str(tenant_id)}:{namespace}:*"
        cursor = 0
        while True:
            cursor, keys = await self.redis_client.scan(cursor, match=pattern, count=500)
            if keys:
                await self.redis_client.delete(*keys)
            if cursor == 0:
                break


def generate_etag(data: dict[str, Any]) -> str:
    data_str = json.dumps(data, sort_keys=True)
    etag_hash = hashlib.sha256(data_str.encode("utf-8")).hexdigest()[:12]
    return f'"{etag_hash}"'
