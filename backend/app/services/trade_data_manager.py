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

# --- default_trade_data.json (중간진입 기본 데이터) ---

_DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "data" / "tasks" / "default_trade_data.json"
)


def _load_default_trade_data() -> dict:
    try:
        with open(_DEFAULT_DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        # _comment 키 제거
        data.pop("_comment", None)
        return data
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


_DEFAULT_TRADE_DATA = _load_default_trade_data()

# 체인 → 이전 체인의 trade_data 키 목록 (중간진입 시 주입할 키)
_CHAIN_PREREQ_KEYS: dict[str, list[str]] = {
    # 수출 체인2 시작 시 → 체인1 데이터 필요
    "export_chain2": ["pi", "contract"],
    # 수출 체인3 시작 시 → 체인1+2 데이터 필요
    "export_chain3": ["pi", "contract", "ci", "pl", "bl"],
    # 수출 체인4 시작 시 → 체인3 데이터 필요
    "export_chain4": ["hs", "export_declaration"],
    # 수출 체인5 시작 시 → 체인1~4 데이터 필요
    "export_chain5": ["pi", "ci", "bl", "co"],
    # 수입 체인B 시작 시 → 체인A 데이터 필요
    "import_chainB": ["import_contract", "lc"],
    # 수입 체인C 시작 시 → 체인A+B 데이터 필요
    "import_chainC": ["import_contract", "import_declaration", "cargo_tracking"],
    # 수입 체인D 시작 시 → 체인B 데이터 필요
    "import_chainD": ["import_declaration", "import_accounting"],
}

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
    # 수입 체인A: 계약·발주
    "IM_CONTRACT_001": "import_contract",
    # LC_001은 이미 수출 체인5에서 "lc"로 매핑됨 (수입 L/C도 동일 키 사용)
    "PURCHASE_CERT_001": "purchase_cert",
    # 수입 체인B: 수입통관
    "IM_REQ_001": "import_req",
    "IM_DEC_001": "import_declaration",
    "BONDED_001": "bonded",
    # 수입 체인C: 물류·입고
    "CARGO_TRACK_001": "cargo_tracking",
    "DO_001": "do_exchange",
    "DEMURRAGE_001": "demurrage",
    "INSPECT_001": "inspection",
    # 수입 체인D: 정산
    "IM_ACCT_001": "import_accounting",
    "IM_COST_001": "import_cost",
    # 공통: 환율관리
    "FX_EXPOSURE_001": "fx_exposure",
    "FX_HEDGE_001": "fx_hedge",
    "FX_REPORT_001": "fx_report",
    # 공통: 이슈대응
    "CLAIM_001": "claim",
    "OV_001": "origin_verify",
    # 공통: 보고서
    "EXHIBIT_001": "exhibition",
    "PERF_001": "performance",
    "DORMANT_001": "dormant_buyer",
    # 심화
    "AEO_001": "certified_exporter",
    "AMEND_DEC_001": "amended_dec",
    "BIZ_PLAN_001": "biz_plan",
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
        """새 거래 세션 생성.

        중간 체인 진입 시 이전 체인 데이터가 없으면
        default_trade_data.json에서 기본값을 주입합니다.
        """
        trade_data = dict(_INITIAL_TRADE_DATA)

        # 중간진입 default_data 주입
        if chain_id and chain_id in _CHAIN_PREREQ_KEYS:
            prereq_keys = _CHAIN_PREREQ_KEYS[chain_id]
            for key in prereq_keys:
                if key in _DEFAULT_TRADE_DATA and not trade_data.get(key):
                    trade_data[key] = dict(_DEFAULT_TRADE_DATA[key])

        session = TradeSession(
            user_id=user_id,
            profile_id=profile_id,
            session_type=session_type,
            chain_id=chain_id,
            trade_data=trade_data,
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
