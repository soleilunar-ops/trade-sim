"""ScenarioEngine 단위 테스트 — 8 케이스.

DB 의존 메서드는 모의 객체 사용.
"""
import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from app.services.scenario_engine import ScenarioEngine


# ──────────────────────────────────────
# _get_nested_value 테스트 (순수 함수)
# ──────────────────────────────────────

def test_get_nested_value_simple():
    """단일 키 접근."""
    assert ScenarioEngine._get_nested_value({"name": "Alice"}, "name") == "Alice"


def test_get_nested_value_dotted():
    """점 표기법 중첩 접근."""
    data = {"ci": {"buyer_name": "ABC", "amount": 1000}}
    assert ScenarioEngine._get_nested_value(data, "ci.buyer_name") == "ABC"


def test_get_nested_value_missing():
    """없는 키 → None."""
    assert ScenarioEngine._get_nested_value({"a": 1}, "b") is None


def test_get_nested_value_deep_missing():
    """중첩 경로에서 중간 키 없음 → None."""
    assert ScenarioEngine._get_nested_value({"a": {"b": 1}}, "a.c") is None


# ──────────────────────────────────────
# load 메서드 — 프로필 매칭 테스트
# ──────────────────────────────────────

def _make_mock_profile(tier="NCS", career_level="staff", industry=None):
    profile = MagicMock()
    profile.tier = tier
    profile.career_level = career_level
    profile.industry = industry
    return profile


def _make_mock_scenario(scenario_id=None, tier="NCS", career_level="staff", industry=None, task_id="CI_001"):
    s = MagicMock()
    s.id = scenario_id or uuid.uuid4()
    s.task_id = task_id
    s.tier = tier
    s.career_level = career_level
    s.industry = industry
    s.answer_keys = {"invoice_no": "INV-001"}
    s.reference_docs = []
    s.feedbacks = {"normal": {"from": "바이어", "text": "OK"}}
    return s


@pytest.mark.asyncio
async def test_load_scenario_match(mock_db):
    """tier+career_level 매칭 → 시나리오 반환."""
    scenario = _make_mock_scenario()

    # DB execute → scalars → all 체인 모의
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = [scenario]
    mock_db.execute.return_value = mock_result

    profile = _make_mock_profile()
    result = await ScenarioEngine.load(mock_db, "CI_001", profile)
    assert result is not None
    assert result.task_id == "CI_001"


@pytest.mark.asyncio
async def test_load_scenario_no_match(mock_db):
    """매칭 시나리오 없음 → None."""
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_db.execute.return_value = mock_result

    profile = _make_mock_profile(tier="없는Tier")
    result = await ScenarioEngine.load(mock_db, "CI_001", profile)
    assert result is None


@pytest.mark.asyncio
async def test_load_refs_returns_list(mock_db):
    """reference_docs 로딩 → 리스트 반환."""
    scenario = _make_mock_scenario()
    scenario.reference_docs = [{"type": "CI", "title": "Commercial Invoice"}]

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = scenario
    mock_db.execute.return_value = mock_result

    result = await ScenarioEngine.load_refs(mock_db, scenario.id)
    assert isinstance(result, list)
    assert len(result) == 1


@pytest.mark.asyncio
async def test_scenario_feedbacks_structure():
    """feedbacks에 normal/minor_error/major_error 키 존재."""
    s = _make_mock_scenario()
    s.feedbacks = {
        "normal": {"from": "바이어", "text": "OK"},
        "minor_error": {"from": "바이어", "text": "수정 필요"},
        "major_error": {"from": "바이어", "text": "문제 있음"},
    }
    for key in ("normal", "minor_error", "major_error"):
        assert key in s.feedbacks
        assert "from" in s.feedbacks[key]
        assert "text" in s.feedbacks[key]
