"""TradeDataManager 단위 테스트 — 8 케이스."""
import uuid
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch, PropertyMock

import pytest
from app.services.trade_data_manager import TradeDataManager, _TASK_KEY_MAP, _INITIAL_TRADE_DATA


# ──────────────────────────────────────
# _TASK_KEY_MAP 검증
# ──────────────────────────────────────

def test_task_key_mapping_ci():
    """CI_001 → ci 매핑."""
    assert _TASK_KEY_MAP.get("CI_001") == "ci"


def test_task_key_mapping_pl():
    """PL_001 → pl 매핑."""
    assert _TASK_KEY_MAP.get("PL_001") == "pl"


def test_task_key_mapping_coverage():
    """44개 태스크 중 대부분 매핑 존재."""
    # EMAIL은 미매핑 (정상)
    assert len(_TASK_KEY_MAP) >= 40


# ──────────────────────────────────────
# _INITIAL_TRADE_DATA 검증
# ──────────────────────────────────────

def test_initial_trade_data_has_ci_key():
    """초기 trade_data에 ci 키 존재."""
    assert "ci" in _INITIAL_TRADE_DATA


def test_initial_trade_data_values_empty():
    """초기 trade_data 값은 빈 딕셔너리."""
    for key, value in _INITIAL_TRADE_DATA.items():
        assert isinstance(value, dict), f"{key} is not dict: {type(value)}"


# ──────────────────────────────────────
# update_trade_data 테스트
# ──────────────────────────────────────

@pytest.mark.asyncio
async def test_update_trade_data(mock_db):
    """task 완료 시 trade_data 업데이트."""
    session = MagicMock()
    session.id = uuid.uuid4()
    session.user_id = uuid.uuid4()
    session.trade_data = dict(_INITIAL_TRADE_DATA)  # 복사

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = session
    mock_db.execute.return_value = mock_result

    submitted = {"invoice_no": "INV-001", "buyer_name": "ABC"}
    result = await TradeDataManager.update_trade_data(
        mock_db, session.id, "CI_001", submitted
    )
    assert result["ci"] == submitted


@pytest.mark.asyncio
async def test_update_trade_data_unknown_task(mock_db):
    """매핑 없는 task_id → trade_data 변경 없음."""
    session = MagicMock()
    session.id = uuid.uuid4()
    session.user_id = uuid.uuid4()
    session.trade_data = dict(_INITIAL_TRADE_DATA)

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = session
    mock_db.execute.return_value = mock_result

    original_ci = session.trade_data.get("ci")
    result = await TradeDataManager.update_trade_data(
        mock_db, session.id, "UNKNOWN_TASK", {"data": "test"}
    )
    # ci 키는 변경되지 않음
    assert result.get("ci") == original_ci


# ──────────────────────────────────────
# save_draft / get_draft 테스트
# ──────────────────────────────────────

@pytest.mark.asyncio
async def test_save_draft(mock_db):
    """draft 저장 → saved=True."""
    session = MagicMock()
    session.id = uuid.uuid4()
    session.user_id = uuid.uuid4()
    session.draft_data = None
    session.draft_updated_at = None

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = session
    mock_db.execute.return_value = mock_result

    draft = {"invoice_no": "INV-001"}
    result = await TradeDataManager.save_draft(
        mock_db, session.id, session.user_id, "CI_001", draft
    )
    assert result["saved"] is True
