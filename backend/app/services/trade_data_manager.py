import json
from datetime import datetime
from pathlib import Path
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.trade_session import TradeSession
from app.services.scenario_engine import ScenarioEngine


# --- trade_data_schema.json 1회 캐싱 ---

_SCHEMA_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "data" / "tasks" / "trade_data_schema.json"
)


def _load_trade_data_schema() -> dict:
    try:
        with open(_SCHEMA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        top = data.get("top_level_keys", {})
        return {k: {} for k in top}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


_INITIAL_TRADE_DATA = _load_trade_data_schema()

# task_id → trade_data 최상위 키 매핑 (CI_001 → "ci" 등)
_TASK_KEY_MAP = {
    # 수출 체인1: 영업·계약
    "PI_001": "pi", "PI_002": "pi",
    "CONTRACT_001": "contract",
    # 수출 체인2: 서류·선적
    "CI_001": "ci", "CI_002": "ci", "CI_003": "ci",
    "PL_001": "pl", "PL_002": "pl",
    "SI_001": "si",
    "CLP_001": "clp",
    "BL_001": "bl", "BL_002": "bl",
    "SHIP_NOTICE_001": "ship_notice",
    # 수출 체인3: 통관
    "HS_001": "hs",
    "EX_REQ_001": "ex_req",
    "EX_DEC_001": "export_declaration",
    # 수출 체인1: 영업·계약 (신규)
    "MARKET_001": "market_research",
    "BUYER_001": "buyer",
    "ORDER_001": "order",
    # 수출 체인4: FTA
    "CO_001": "co",
    "PSR_001": "psr",
    "OC_001": "oc",
    # 수출 체인5: 대금
    "LC_001": "lc", "LC_002": "lc",
    "DOC_SET_001": "doc_set",
    "PAYMENT_001": "payment",
    "DRAWBACK_001": "drawback",
    # 수입
    "IM_DEC_001": "import_declaration",
}


class TradeDataManager:
    """거래 세션 관리 + 자동저장 + trade_data 업데이트 서비스."""

    @staticmethod
    async def create_session(
        db: AsyncSession,
        user_id: UUID,
        profile_id: UUID,
        session_type: str,
        chain_id: str | None = None,
    ) -> TradeSession:
        """새 거래 세션 생성."""
        session = TradeSession(
            user_id=user_id,
            profile_id=profile_id,
            session_type=session_type,
            chain_id=chain_id,
            trade_data=dict(_INITIAL_TRADE_DATA),
            draft_data={},
            status="active",
        )
        db.add(session)
        await db.flush()
        return session

    @staticmethod
    async def get_session(
        db: AsyncSession, session_id: UUID, user_id: UUID
    ) -> TradeSession | None:
        """세션 조회 + 소유권 확인."""
        result = await db.execute(
            select(TradeSession).where(
                TradeSession.id == session_id,
                TradeSession.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def update_trade_data(
        db: AsyncSession,
        session_id: UUID,
        task_id: str,
        submitted_data: dict,
    ) -> dict:
        """태스크 완료 시 trade_data 업데이트 (체인 모드)."""
        result = await db.execute(
            select(TradeSession).where(TradeSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if not session:
            return {}

        trade_data = dict(session.trade_data or {})

        # task_id → 최상위 키 매핑
        top_key = _TASK_KEY_MAP.get(task_id)
        if top_key:
            trade_data[top_key] = submitted_data
        else:
            # 매핑 없으면 task_id 소문자로 저장
            trade_data[task_id.lower()] = submitted_data

        session.trade_data = trade_data
        session.current_task_id = task_id
        await db.flush()
        return trade_data

    @staticmethod
    async def save_draft(
        db: AsyncSession,
        session_id: UUID,
        user_id: UUID,
        task_id: str,
        draft_data: dict,
        client_updated_at: datetime | None = None,
    ) -> dict:
        """자동저장 (optimistic locking)."""
        result = await db.execute(
            select(TradeSession).where(
                TradeSession.id == session_id,
                TradeSession.user_id == user_id,
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            return {"saved": False, "error": "session_not_found"}

        # optimistic locking: 서버에 더 최신이 있으면 409
        if (
            client_updated_at
            and session.draft_updated_at
            and session.draft_updated_at > client_updated_at
        ):
            return {
                "saved": False,
                "error": "conflict",
                "server_draft_updated_at": session.draft_updated_at.isoformat(),
                "server_draft_data": session.draft_data,
            }

        now = datetime.utcnow()
        session.draft_data = draft_data
        session.draft_task_id = task_id
        session.draft_updated_at = now
        await db.flush()

        return {"saved": True, "draft_updated_at": now.isoformat()}

    @staticmethod
    async def get_draft(
        db: AsyncSession, session_id: UUID, user_id: UUID
    ) -> dict:
        """임시저장 데이터 복원."""
        result = await db.execute(
            select(TradeSession).where(
                TradeSession.id == session_id,
                TradeSession.user_id == user_id,
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            return {"draft_data": {}, "draft_task_id": None, "draft_updated_at": None}

        return {
            "draft_data": session.draft_data or {},
            "draft_task_id": session.draft_task_id,
            "draft_updated_at": (
                session.draft_updated_at.isoformat()
                if session.draft_updated_at
                else None
            ),
        }

    @staticmethod
    async def get_default_data(
        db: AsyncSession, session_id: UUID, task_id: str
    ) -> dict:
        """중간 진입 시 기본 데이터."""
        return await ScenarioEngine.generate_default_data(db, task_id, None)
