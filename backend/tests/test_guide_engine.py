"""GuideEngine 단위 테스트 — 6 케이스.

DB 의존 메서드는 모의 객체 사용.
"""
import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest
from app.services.guide_engine import GuideEngine


USER_ID = uuid.uuid4()
PROFILE_ID = uuid.uuid4()
TASK_ID = "CI_001"


@pytest.mark.asyncio
async def test_get_guide_level_default(mock_db):
    """레코드 없는 필드 → get_levels 결과에 포함되지 않음 (호출자가 기본값 3 적용)."""
    mock_result = MagicMock()
    mock_result.all.return_value = []
    mock_db.execute.return_value = mock_result
    levels = await GuideEngine.get_levels(mock_db, USER_ID, PROFILE_ID, TASK_ID)
    assert isinstance(levels, dict)
    assert len(levels) == 0


@pytest.mark.asyncio
async def test_adjust_level_down_on_correct(mock_db):
    """정답(100점) → 레벨 -1."""
    # get_levels 모의 → 현재 레벨 2
    mock_result = MagicMock()
    Row = MagicMock()
    Row.field_key = "invoice_no"
    Row.guide_level = 2
    mock_result.all.return_value = [Row]
    mock_db.execute.return_value = mock_result

    auto = {"errors": []}
    rule = {"field_results": [{"field_key": "invoice_no", "score": 100, "status": "correct"}]}

    levels = await GuideEngine.update_levels(mock_db, USER_ID, PROFILE_ID, TASK_ID, auto, rule)
    assert levels["invoice_no"] == 1  # 2 → 1


@pytest.mark.asyncio
async def test_adjust_level_up_on_error(mock_db):
    """오답(score<70) → 레벨 +1."""
    mock_result = MagicMock()
    Row = MagicMock()
    Row.field_key = "amount"
    Row.guide_level = 1
    mock_result.all.return_value = [Row]
    mock_db.execute.return_value = mock_result

    auto = {"errors": []}
    rule = {"field_results": [{"field_key": "amount", "score": 50, "status": "major_error"}]}

    levels = await GuideEngine.update_levels(mock_db, USER_ID, PROFILE_ID, TASK_ID, auto, rule)
    assert levels["amount"] == 2  # 1 → 2


@pytest.mark.asyncio
async def test_level_min_bound(mock_db):
    """레벨 0에서 정답 → 0 유지 (음수 안 됨)."""
    mock_result = MagicMock()
    Row = MagicMock()
    Row.field_key = "name"
    Row.guide_level = 0
    mock_result.all.return_value = [Row]
    mock_db.execute.return_value = mock_result

    auto = {"errors": []}
    rule = {"field_results": [{"field_key": "name", "score": 100, "status": "correct"}]}

    levels = await GuideEngine.update_levels(mock_db, USER_ID, PROFILE_ID, TASK_ID, auto, rule)
    assert levels["name"] == 0  # max(0, 0-1) = 0


@pytest.mark.asyncio
async def test_level_max_bound(mock_db):
    """레벨 3에서 오답 → 3 유지 (4 안 됨)."""
    mock_result = MagicMock()
    Row = MagicMock()
    Row.field_key = "name"
    Row.guide_level = 3
    mock_result.all.return_value = [Row]
    mock_db.execute.return_value = mock_result

    auto = {"errors": []}
    rule = {"field_results": [{"field_key": "name", "score": 30, "status": "major_error"}]}

    levels = await GuideEngine.update_levels(mock_db, USER_ID, PROFILE_ID, TASK_ID, auto, rule)
    assert levels["name"] == 3  # min(3, 3+1) = 3


@pytest.mark.asyncio
async def test_toggle_guide():
    """toggle_guide → 전달값 그대로 반환."""
    db = AsyncMock()
    assert await GuideEngine.toggle_guide(db, USER_ID, PROFILE_ID, True) is True
    assert await GuideEngine.toggle_guide(db, USER_ID, PROFILE_ID, False) is False
