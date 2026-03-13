"""EvaluationEngine 단위 테스트 — 15 케이스."""
import pytest
from app.services.evaluation_engine import EvaluationEngine
from tests.conftest import make_fields


# ============================================================
# auto_validate 테스트 (1단계)
# ============================================================

@pytest.mark.asyncio
async def test_auto_validate_all_required_present(ci_fields, ci_correct_submission):
    """필수 필드 전부 입력 → valid=True."""
    result = await EvaluationEngine.auto_validate(ci_correct_submission, ci_fields)
    assert result["valid"] is True
    assert result["error_count"] == 0


@pytest.mark.asyncio
async def test_auto_validate_missing_required(ci_fields):
    """필수 필드 누락 → valid=False, missing 에러."""
    submission = {"remarks": "test"}  # 필수 필드 모두 누락
    result = await EvaluationEngine.auto_validate(submission, ci_fields)
    assert result["valid"] is False
    missing = [e for e in result["errors"] if e["error_type"] == "missing"]
    # invoice_no, invoice_date, buyer_name, quantity, total_amount, trade_terms = 6개
    assert len(missing) == 6


@pytest.mark.asyncio
async def test_auto_validate_empty_string_is_missing():
    """빈 문자열은 누락으로 처리."""
    fields = make_fields([{"field_key": "name", "is_required": True}])
    result = await EvaluationEngine.auto_validate({"name": ""}, fields)
    assert result["valid"] is False
    assert result["errors"][0]["error_type"] == "missing"


@pytest.mark.asyncio
async def test_auto_validate_format_date():
    """잘못된 날짜 형식 → invalid_format."""
    fields = make_fields([{"field_key": "date", "field_type": "date", "is_required": False}])
    result = await EvaluationEngine.auto_validate({"date": "03-01-2026"}, fields)
    assert result["valid"] is False
    assert result["errors"][0]["error_type"] == "invalid_format"


@pytest.mark.asyncio
async def test_auto_validate_format_number():
    """숫자 필드에 문자열 → invalid_format."""
    fields = make_fields([{"field_key": "qty", "field_type": "number", "is_required": False}])
    result = await EvaluationEngine.auto_validate({"qty": "abc"}, fields)
    assert result["valid"] is False
    assert result["errors"][0]["error_type"] == "invalid_format"


@pytest.mark.asyncio
async def test_auto_validate_select_invalid_option():
    """유효하지 않은 선택지 → invalid_option."""
    fields = make_fields([{"field_key": "terms", "field_type": "select", "options": ["FOB", "CIF"]}])
    result = await EvaluationEngine.auto_validate({"terms": "EXW"}, fields)
    assert result["valid"] is False
    assert result["errors"][0]["error_type"] == "invalid_option"


# ============================================================
# rule_evaluate 테스트 (2단계)
# ============================================================

@pytest.mark.asyncio
async def test_rule_evaluate_exact_match(ci_fields, ci_answer_keys, ci_correct_submission):
    """전체 정답 → 100점 (textarea 제외)."""
    result = await EvaluationEngine.rule_evaluate(ci_correct_submission, ci_answer_keys, ci_fields)
    assert result["total_score"] == 100.0
    assert result["major_error_count"] == 0
    assert result["minor_error_count"] == 0


@pytest.mark.asyncio
async def test_rule_evaluate_partial_text():
    """텍스트 오타 (편집거리 ≤2) → 부분점수 80."""
    fields = make_fields([{"field_key": "name"}])
    answer = {"name": "Samsung"}
    submitted = {"name": "Samsing"}  # 편집거리 1
    result = await EvaluationEngine.rule_evaluate(submitted, answer, fields)
    assert result["field_results"][0]["score"] == 80
    assert result["field_results"][0]["status"] == "minor_error"


@pytest.mark.asyncio
async def test_rule_evaluate_number_tolerance():
    """숫자 1% 이내 → 90점."""
    fields = make_fields([{"field_key": "amount", "field_type": "number"}])
    answer = {"amount": "10000"}
    submitted = {"amount": "10050"}  # 0.5% 차이
    result = await EvaluationEngine.rule_evaluate(submitted, answer, fields)
    assert result["field_results"][0]["score"] == 90


@pytest.mark.asyncio
async def test_rule_evaluate_number_beyond_tolerance():
    """숫자 10% 초과 → 0점."""
    fields = make_fields([{"field_key": "amount", "field_type": "number"}])
    answer = {"amount": "10000"}
    submitted = {"amount": "15000"}  # 50% 차이
    result = await EvaluationEngine.rule_evaluate(submitted, answer, fields)
    assert result["field_results"][0]["score"] == 0
    assert result["field_results"][0]["status"] == "major_error"


@pytest.mark.asyncio
async def test_rule_evaluate_select_correct():
    """선택지 정답 → 100점."""
    fields = make_fields([{"field_key": "terms", "field_type": "select"}])
    answer = {"terms": "FOB"}
    result = await EvaluationEngine.rule_evaluate({"terms": "FOB"}, answer, fields)
    assert result["field_results"][0]["score"] == 100


@pytest.mark.asyncio
async def test_rule_evaluate_textarea_not_scored():
    """textarea → score=None, status=not_scored."""
    fields = make_fields([{"field_key": "note", "field_type": "textarea"}])
    answer = {"note": "anything"}
    result = await EvaluationEngine.rule_evaluate({"note": "my answer"}, answer, fields)
    assert result["field_results"][0]["score"] is None
    assert result["field_results"][0]["status"] == "not_scored"


# ============================================================
# calc_grade 테스트 (등급 결정)
# ============================================================

@pytest.mark.asyncio
async def test_calc_grade_A():
    """90점 이상 → A."""
    auto = {"valid": True, "errors": [], "error_count": 0}
    rule = {"total_score": 95.0, "field_results": [], "scored_count": 5,
            "correct_count": 5, "minor_error_count": 0, "major_error_count": 0}
    result = await EvaluationEngine.calc_grade(auto, rule)
    assert result["grade"] == "A"


@pytest.mark.asyncio
async def test_calc_grade_override_missing_required():
    """필수 누락 → D 강제."""
    auto = {"valid": False, "errors": [{"error_type": "missing", "field_key": "x"}], "error_count": 1}
    rule = {"total_score": 92.0, "field_results": [], "scored_count": 5,
            "correct_count": 5, "minor_error_count": 0, "major_error_count": 0}
    result = await EvaluationEngine.calc_grade(auto, rule)
    assert result["grade"] == "D"
    assert len(result["overrides_applied"]) >= 1


@pytest.mark.asyncio
async def test_calc_grade_override_major_errors():
    """중대 오류 2개 이상 + A등급 점수 → C 상한."""
    auto = {"valid": True, "errors": [], "error_count": 0}
    rule = {"total_score": 95.0, "field_results": [], "scored_count": 5,
            "correct_count": 3, "minor_error_count": 0, "major_error_count": 2}
    result = await EvaluationEngine.calc_grade(auto, rule)
    assert result["grade"] == "C"
    assert result["grade_before_override"] == "A"
