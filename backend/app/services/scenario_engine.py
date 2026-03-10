from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from uuid import UUID

from app.models.scenario import Scenario
from app.models.trade_session import TradeSession
from app.models.task_data_flow import TaskDataFlow
from app.models.user_profile import UserProfile


class ScenarioEngine:
    """시나리오 로딩, 프로필 매칭, 체인 모드 데이터 주입을 담당하는 핵심 서비스."""

    @staticmethod
    async def load(
        db: AsyncSession, task_id: str, profile: UserProfile
    ) -> Scenario | None:
        """프로필(tier, career_level, industry) 기반 시나리오 매칭.

        원안의 tier_diff/year_diff는 Task 모델 컬럼이므로
        Scenario.tier/career_level로 매칭 (DB 정합성 보정).

        매칭 우선순위: industry 정확 매칭 > industry IS NULL > 첫 번째 결과.
        """
        result = await db.execute(
            select(Scenario).where(
                Scenario.task_id == task_id,
                Scenario.tier == profile.tier,
                Scenario.career_level == profile.career_level,
                or_(
                    Scenario.industry.is_(None),
                    Scenario.industry == profile.industry,
                ),
            )
        )
        candidates = result.scalars().all()

        if not candidates:
            return None

        # industry 정확 매칭 우선
        for s in candidates:
            if s.industry is not None and s.industry == profile.industry:
                return s

        # industry가 null인 범용 시나리오
        for s in candidates:
            if s.industry is None:
                return s

        return candidates[0]

    @staticmethod
    async def load_by_id(
        db: AsyncSession, scenario_id: UUID
    ) -> Scenario | None:
        """ID로 시나리오 직접 로딩 (task relationship eager loading)."""
        result = await db.execute(
            select(Scenario)
            .where(Scenario.id == scenario_id)
            .options(selectinload(Scenario.task))
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def load_refs(db: AsyncSession, scenario_id: UUID) -> list:
        """시나리오 참조문서(reference_docs) 반환. None이면 빈 리스트."""
        result = await db.execute(
            select(Scenario.reference_docs).where(Scenario.id == scenario_id)
        )
        refs = result.scalar_one_or_none()
        if refs is None:
            return []
        # JSONB 배열이면 그대로, 객체면 리스트로 감싸기
        return refs if isinstance(refs, list) else [refs]

    @staticmethod
    async def inject_trade_data(
        db: AsyncSession, scenario: Scenario, session: TradeSession
    ) -> dict:
        """체인 모드: 이전 태스크 trade_data → 현재 태스크 입력 매핑.

        TaskDataFlow.field_mappings 예: {"buyer_name": "ci.buyer_name"}
        → trade_data에서 ci.buyer_name 값을 꺼내 buyer_name 키로 주입.
        """
        trade_data = session.trade_data or {}

        # 현재 태스크로 들어오는 데이터 흐름 조회
        result = await db.execute(
            select(TaskDataFlow).where(
                TaskDataFlow.to_task_id == scenario.task_id
            )
        )
        flows = result.scalars().all()

        if not flows:
            return trade_data

        injected = {}
        for flow in flows:
            mappings = flow.field_mappings or {}
            for target_key, source_key in mappings.items():
                value = ScenarioEngine._get_nested_value(trade_data, source_key)
                if value is not None:
                    injected[target_key] = value

        return injected

    @staticmethod
    async def generate_default_data(
        db: AsyncSession, task_id: str, chain_id: str | None
    ) -> dict:
        """개별 모드: 기본 데이터 생성.

        task_data_flows에 default_data 컬럼이 없으므로 빈 dict 반환.
        Phase 3에서 실제 시나리오 데이터 투입 시 구체화 예정.
        """
        return {}

    @staticmethod
    def _get_nested_value(data: dict, dotted_key: str):
        """중첩 dict에서 dotted key로 값 접근.

        예: _get_nested_value({"ci": {"buyer_name": "X"}}, "ci.buyer_name") → "X"
        존재하지 않는 키는 None 반환.
        """
        keys = dotted_key.split(".")
        current = data
        for key in keys:
            if not isinstance(current, dict):
                return None
            current = current.get(key)
            if current is None:
                return None
        return current
