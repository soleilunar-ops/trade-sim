from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.user_guide_level import UserGuideLevel


class GuideEngine:
    """필드별 가이드 레벨(0~3) 조회·조절 서비스."""

    @staticmethod
    async def get_levels(
        db: AsyncSession,
        user_id: UUID,
        profile_id: UUID,
        task_id: str,
    ) -> dict[str, int]:
        """필드별 가이드 레벨 조회. 레코드 없는 필드는 3으로 간주."""
        result = await db.execute(
            select(UserGuideLevel.field_key, UserGuideLevel.guide_level).where(
                UserGuideLevel.user_id == user_id,
                UserGuideLevel.profile_id == profile_id,
                UserGuideLevel.task_id == task_id,
            )
        )
        return {row.field_key: row.guide_level for row in result.all()}

    @staticmethod
    async def update_levels(
        db: AsyncSession,
        user_id: UUID,
        profile_id: UUID,
        task_id: str,
        auto_result: dict,
        rule_result: dict,
    ) -> dict[str, int]:
        """채점 결과에 따라 가이드 레벨 자동 조절 (upsert)."""
        if not auto_result:
            auto_result = {"errors": []}
        if not rule_result:
            rule_result = {"field_results": []}

        # 현재 레벨 조회
        current = await GuideEngine.get_levels(
            db, user_id, profile_id, task_id
        )

        # 변경 계산
        changes: dict[str, int] = {}

        # rule_result field_results 기반
        for fr in rule_result.get("field_results", []):
            fk = fr.get("field_key", "")
            score = fr.get("score")
            if score is None:
                continue
            level = current.get(fk, 3)
            if score == 100:
                level = max(0, level - 1)
            elif score < 70:
                level = min(3, level + 1)
            changes[fk] = level

        # auto_result errors 기반
        for err in auto_result.get("errors", []):
            fk = err.get("field_key", "")
            if not fk:
                continue
            level = changes.get(fk, current.get(fk, 3))
            level = min(3, level + 1)
            changes[fk] = level

        # upsert
        now = datetime.utcnow()
        for fk, level in changes.items():
            stmt = pg_insert(UserGuideLevel).values(
                user_id=user_id,
                profile_id=profile_id,
                task_id=task_id,
                field_key=fk,
                guide_level=level,
                updated_at=now,
            ).on_conflict_do_update(
                index_elements=["user_id", "profile_id", "task_id", "field_key"],
                set_={"guide_level": level, "updated_at": now},
            )
            await db.execute(stmt)

        await db.flush()

        # 최종 레벨 반환
        current.update(changes)
        return current

    @staticmethod
    async def toggle_guide(
        db: AsyncSession,
        user_id: UUID,
        profile_id: UUID,
        enabled: bool,
    ) -> bool:
        """가이드 ON/OFF 토글. user_profiles에 컬럼 없으므로 클라이언트 측 관리."""
        return enabled
