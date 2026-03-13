"""FeedbackGenerator 단위 테스트 — 8 케이스."""
import pytest
from app.services.feedback_generator import FeedbackGenerator


@pytest.mark.asyncio
async def test_feedback_normal(ci_feedbacks):
    """A등급 → normal 피드백."""
    auto = {"errors": [], "error_count": 0}
    rule = {"field_results": []}
    result = await FeedbackGenerator.select(ci_feedbacks, "A", auto, rule)
    assert result["feedback"]["type"] == "normal"
    assert result["needs_revision"] is False


@pytest.mark.asyncio
async def test_feedback_minor_error(ci_feedbacks):
    """B등급 → minor_error 피드백."""
    auto = {"errors": [], "error_count": 0}
    rule = {"field_results": [{"field_key": "qty", "status": "minor_error"}]}
    result = await FeedbackGenerator.select(ci_feedbacks, "B", auto, rule)
    assert result["feedback"]["type"] == "minor_error"
    assert result["needs_revision"] is False


@pytest.mark.asyncio
async def test_feedback_major_error_C(ci_feedbacks):
    """C등급 → major_error 피드백 + needs_revision=True."""
    auto = {"errors": [], "error_count": 0}
    rule = {"field_results": [{"field_key": "amount", "status": "major_error"}]}
    result = await FeedbackGenerator.select(ci_feedbacks, "C", auto, rule)
    assert result["feedback"]["type"] == "major_error"
    assert result["needs_revision"] is True


@pytest.mark.asyncio
async def test_feedback_major_error_D(ci_feedbacks):
    """D등급 → major_error 피드백 + needs_revision=True."""
    auto = {"errors": [{"error_type": "missing", "field_key": "x"}], "error_count": 1}
    rule = {"field_results": []}
    result = await FeedbackGenerator.select(ci_feedbacks, "D", auto, rule)
    assert result["feedback"]["type"] == "major_error"
    assert result["needs_revision"] is True


@pytest.mark.asyncio
async def test_feedback_with_error_summary():
    """오류 필드 요약에 missing + incorrect 포함."""
    auto = {"errors": [
        {"error_type": "missing", "field_key": "buyer"},
        {"error_type": "invalid_format", "field_key": "date"},
    ], "error_count": 2}
    rule = {"field_results": [
        {"field_key": "amount", "status": "major_error"},
        {"field_key": "qty", "status": "minor_error"},
    ]}
    result = await FeedbackGenerator.select(None, "D", auto, rule)
    summary = result["error_summary"]
    assert "buyer" in summary["missing_fields"]
    assert "date" in summary["format_errors"]
    assert summary["total_error_count"] == 4


@pytest.mark.asyncio
async def test_feedback_missing_feedbacks():
    """feedbacks=None → 기본 메시지."""
    auto = {"errors": [], "error_count": 0}
    rule = {"field_results": []}
    result = await FeedbackGenerator.select(None, "A", auto, rule)
    assert result["feedback"]["from"] == "시스템"
    assert result["feedback"]["type"] == "normal"


@pytest.mark.asyncio
async def test_feedback_incorrect_fields_limit():
    """incorrect_fields는 최대 3개까지만 표시."""
    rule = {"field_results": [
        {"field_key": f"field_{i}", "status": "minor_error"}
        for i in range(5)
    ]}
    result = await FeedbackGenerator.select(None, "B", {"errors": [], "error_count": 0}, rule)
    assert len(result["error_summary"]["incorrect_fields"]) == 3


@pytest.mark.asyncio
async def test_feedback_korean_tone(ci_feedbacks):
    """피드백 텍스트가 한국어."""
    auto = {"errors": [], "error_count": 0}
    rule = {"field_results": []}
    result = await FeedbackGenerator.select(ci_feedbacks, "A", auto, rule)
    assert "인보이스" in result["feedback"]["text"]
