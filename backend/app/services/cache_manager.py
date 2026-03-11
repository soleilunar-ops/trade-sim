"""외부 API 캐시 관리 서비스.

ExternalDataCache 테이블을 활용한 환율/HS코드/FTA PSR 캐싱.
장애 시 이전 데이터 사용 (graceful degradation).
"""

from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.external_data_cache import ExternalDataCache


class CacheManager:
    """외부 데이터 캐시 조회/저장 서비스."""

    @staticmethod
    async def get(db: AsyncSession, data_type: str, data_key: str) -> dict | None:
        """캐시 조회. 만료되었어도 반환 (장애 시 이전 데이터 사용)."""
        result = await db.execute(
            select(ExternalDataCache).where(
                ExternalDataCache.data_type == data_type,
                ExternalDataCache.data_key == data_key,
            )
        )
        cache = result.scalar_one_or_none()
        if not cache:
            return None
        return {
            "data": cache.data_value,
            "fetched_at": cache.fetched_at.isoformat() if cache.fetched_at else None,
            "expired": cache.expires_at < datetime.utcnow() if cache.expires_at else False,
        }

    @staticmethod
    async def get_value(db: AsyncSession, data_type: str, data_key: str) -> dict | None:
        """캐시 값만 반환 (메타데이터 없이)."""
        cached = await CacheManager.get(db, data_type, data_key)
        return cached["data"] if cached else None

    @staticmethod
    async def set(
        db: AsyncSession,
        data_type: str,
        data_key: str,
        data_value: dict,
        ttl_hours: int = 24,
        source_url: str | None = None,
    ) -> None:
        """캐시 upsert."""
        now = datetime.utcnow()
        stmt = pg_insert(ExternalDataCache).values(
            data_type=data_type,
            data_key=data_key,
            data_value=data_value,
            source_url=source_url,
            fetched_at=now,
            expires_at=now + timedelta(hours=ttl_hours),
        ).on_conflict_do_update(
            index_elements=["data_type", "data_key"],
            set_={
                "data_value": data_value,
                "source_url": source_url,
                "fetched_at": now,
                "expires_at": now + timedelta(hours=ttl_hours),
            },
        )
        await db.execute(stmt)
        await db.flush()

    @staticmethod
    async def list_by_type(
        db: AsyncSession, data_type: str, limit: int = 100
    ) -> list[dict]:
        """특정 타입의 캐시 목록 조회."""
        result = await db.execute(
            select(ExternalDataCache)
            .where(ExternalDataCache.data_type == data_type)
            .order_by(ExternalDataCache.fetched_at.desc())
            .limit(limit)
        )
        rows = result.scalars().all()
        return [
            {
                "data_key": r.data_key,
                "data": r.data_value,
                "fetched_at": r.fetched_at.isoformat() if r.fetched_at else None,
                "expired": r.expires_at < datetime.utcnow() if r.expires_at else False,
            }
            for r in rows
        ]

    @staticmethod
    async def delete_expired(db: AsyncSession) -> int:
        """만료된 캐시 삭제."""
        result = await db.execute(
            delete(ExternalDataCache).where(
                ExternalDataCache.expires_at < datetime.utcnow()
            )
        )
        await db.flush()
        return result.rowcount or 0
