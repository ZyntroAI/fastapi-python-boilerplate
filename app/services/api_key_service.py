# app/services/api_key_service.py
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.api_key import ApiKey

KEY_PREFIX = "zk_live_"
_API_KEY_KDF_SALT = b"app_api_key_kdf_v1"
_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_DKLEN = 32


@dataclass(frozen=True)
class IssuedKey:
    id: int
    name: str
    prefix: str
    plaintext: str  # คืนให้ผู้ใช้ครั้งเดียว ไม่มีการเก็บ


def _kdf(raw: str) -> str:
    derived = hashlib.scrypt(
        raw.encode("utf-8"),
        salt=_API_KEY_KDF_SALT,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_SCRYPT_DKLEN,
    )
    return derived.hex()


class ApiKeyService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def issue(self, *, tenant_id: str, name: str) -> IssuedKey:
        raw = KEY_PREFIX + secrets.token_urlsafe(32)
        row = ApiKey(tenant_id=tenant_id, name=name, prefix=raw[:16], key_hash=_kdf(raw))
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return IssuedKey(id=row.id, name=row.name, prefix=row.prefix, plaintext=raw)

    async def list_active(self, tenant_id: str) -> list[ApiKey]:
        stmt = (
            select(ApiKey)
            .where(ApiKey.tenant_id == tenant_id, ApiKey.revoked_at.is_(None))
            .order_by(ApiKey.id)
        )
        return list(await self._session.scalars(stmt))

    async def revoke(self, *, tenant_id: str, key_id: int) -> None:
        stmt = select(ApiKey).where(ApiKey.id == key_id, ApiKey.tenant_id == tenant_id)
        row = await self._session.scalar(stmt)
        if row is None:
            raise NotFoundError("API key not found")  # tenant อื่นจะเห็นเหมือนไม่มี
        if row.revoked_at is None:
            row.revoked_at = datetime.now(timezone.utc)
            await self._session.commit()

    async def resolve(self, raw: str) -> ApiKey | None:
        stmt = select(ApiKey).where(
            ApiKey.key_hash == _kdf(raw), ApiKey.revoked_at.is_(None)
        )
        return await self._session.scalar(stmt)
