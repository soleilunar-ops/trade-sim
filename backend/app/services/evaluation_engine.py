import json
import re
from datetime import datetime
from pathlib import Path

from app.models.task_field import TaskField


# --- scoring_rules.json 1회 캐싱 ---

_SCORING_RULES_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "data" / "tasks" / "scoring_rules.json"
)

_DEFAULT_FIELD_RULES = {
    "text": {"exact_match": 100, "typo_distance_1_2": 80, "completely_wrong": 0},
    "number": {
        "exact": 100, "within_1_percent": 90, "within_5_percent": 70,
        "within_10_percent": 50, "beyond_10_percent": 0,
    },
    "date": {"exact": 100, "within_1_day": 80, "within_7_days": 50, "beyond_7_days": 0},
    "select": {"correct": 100, "incorrect": 0},
    "calculated": {
        "exact": 100, "within_1_percent": 90, "within_5_percent": 70,
        "within_10_percent": 50, "beyond_10_percent": 0,
    },
    "hs_code": {
        "digit_10_match": 100, "digit_6_match": 80,
        "digit_4_match": 50, "digit_2_match": 20, "no_match": 0,
    },
}

_DEFAULT_WEIGHT_RULES = {"critical_field_multiplier": 1.5}


def _load_scoring_rules() -> tuple[dict, dict]:
    try:
        with open(_SCORING_RULES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return (
            data.get("field_types", _DEFAULT_FIELD_RULES),
            data.get("weight_rules", _DEFAULT_WEIGHT_RULES),
        )
    except (FileNotFoundError, json.JSONDecodeError):
        return _DEFAULT_FIELD_RULES, _DEFAULT_WEIGHT_RULES


SCORING_RULES, WEIGHT_RULES = _load_scoring_rules()


# --- grade_rules.json 1회 캐싱 ---

_GRADE_RULES_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "data" / "tasks" / "grade_rules.json"
)

_DEFAULT_GRADE_THRESHOLDS = [
    ("A", 90),
    ("B", 75),
    ("C", 60),
    ("D", 0),
]

_DEFAULT_GRADE_OVERRIDES = {
    "required_field_missing": "D",
    "major_errors_2_or_more": "C_max",
}

_GRADE_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3}


def _load_grade_rules() -> tuple[list[tuple[str, int]], dict]:
    try:
        with open(_GRADE_RULES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        grades = data.get("grades", {})
        thresholds = []
        for letter in ("A", "B", "C", "D"):
            if letter in grades:
                thresholds.append((letter, grades[letter].get("min_score", 0)))
        if not thresholds:
            thresholds = list(_DEFAULT_GRADE_THRESHOLDS)
        thresholds.sort(key=lambda x: x[1], reverse=True)
        overrides = data.get("override_rules", _DEFAULT_GRADE_OVERRIDES)
        return thresholds, overrides
    except (FileNotFoundError, json.JSONDecodeError):
        return list(_DEFAULT_GRADE_THRESHOLDS), dict(_DEFAULT_GRADE_OVERRIDES)


GRADE_THRESHOLDS, GRADE_OVERRIDE_RULES = _load_grade_rules()


# --- 편집거리 (외부 라이브러리 없이 직접 구현) ---

def _levenshtein(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(
                prev[j + 1] + 1,       # 삭제
                curr[j] + 1,            # 삽입
                prev[j] + (c1 != c2),   # 치환
            ))
        prev = curr
    return prev[-1]


# --- 필드 타입별 점수 계산 ---

def _score_text(submitted: str, expected: str, rules: dict) -> int:
    s = submitted.strip().lower()
    e = expected.strip().lower()
    if s == e:
        return rules.get("exact_match", 100)
    dist = _levenshtein(s, e)
    if dist <= 2:
        return rules.get("typo_distance_1_2", 80)
    return rules.get("completely_wrong", 0)


def _score_number(submitted: str, expected: str, rules: dict) -> int:
    try:
        s_val = float(submitted.replace(",", "").strip())
        e_val = float(str(expected).replace(",", "").strip())
    except (ValueError, TypeError):
        return 0
    if s_val == e_val:
        return rules.get("exact", 100)
    if e_val == 0:
        return rules.get("beyond_10_percent", 0)
    pct = abs(s_val - e_val) / abs(e_val) * 100
    if pct <= 1:
        return rules.get("within_1_percent", 90)
    if pct <= 5:
        return rules.get("within_5_percent", 70)
    if pct <= 10:
        return rules.get("within_10_percent", 50)
    return rules.get("beyond_10_percent", 0)


def _score_date(submitted: str, expected: str, rules: dict) -> int:
    try:
        s_dt = datetime.strptime(submitted.strip(), "%Y-%m-%d")
        e_dt = datetime.strptime(expected.strip(), "%Y-%m-%d")
    except (ValueError, TypeError):
        return 0
    diff = abs((s_dt - e_dt).days)
    if diff == 0:
        return rules.get("exact", 100)
    if diff <= 1:
        return rules.get("within_1_day", 80)
    if diff <= 7:
        return rules.get("within_7_days", 50)
    return rules.get("beyond_7_days", 0)


def _score_select(submitted: str, expected: str, rules: dict) -> int:
    if submitted.strip() == str(expected).strip():
        return rules.get("correct", 100)
    return rules.get("incorrect", 0)


def _score_hs_code(submitted: str, expected: str, rules: dict) -> int:
    s = submitted.strip()
    e = expected.strip()
    if s == e:
        return rules.get("digit_10_match", 100)
    if len(s) >= 6 and len(e) >= 6 and s[:6] == e[:6]:
        return rules.get("digit_6_match", 80)
    if len(s) >= 4 and len(e) >= 4 and s[:4] == e[:4]:
        return rules.get("digit_4_match", 50)
    if len(s) >= 2 and len(e) >= 2 and s[:2] == e[:2]:
        return rules.get("digit_2_match", 20)
    return rules.get("no_match", 0)


# --- 메인 엔진 ---

class EvaluationEngine:
    """제출 데이터 검증 엔진.

    Step 2.11: auto_validate (형식 검증)
    Step 2.12: rule_evaluate (정답 비교 + 부분점수)
    Step 2.13: calc_grade (등급 산출)
    """

    @staticmethod
    async def auto_validate(
        submitted_data: dict, task_fields: list[TaskField]
    ) -> dict:
        """제출 데이터의 형식 검증 (1단계).

        검증 항목:
        1. 필수필드 누락 (is_required)
        2. 숫자 형식 (field_type number/calculated)
        3. 날짜 형식 YYYY-MM-DD (field_type date)
        4. select 옵션 유효성 (options JSONB)
        5. validation_rule 패턴 (정규식)

        submitted_data에 task_fields에 없는 추가 필드는 무시.
        """
        errors: list[dict] = []

        for field in task_fields:
            key = field.field_key
            value = submitted_data.get(key)
            value_str = str(value).strip() if value is not None else ""
            is_empty = value is None or value_str == ""

            # 1. 필수필드 누락 체크
            if field.is_required and is_empty:
                errors.append({
                    "field_key": key,
                    "error_type": "missing",
                    "message": "필수 필드가 누락되었습니다",
                })
                continue

            if is_empty:
                continue

            # 2. 숫자 형식 검증
            if field.field_type in ("number", "calculated"):
                try:
                    float(value_str)
                except (ValueError, TypeError):
                    errors.append({
                        "field_key": key,
                        "error_type": "invalid_format",
                        "message": "숫자 형식이 아닙니다",
                    })
                    continue

            # 3. 날짜 형식 검증
            if field.field_type == "date":
                try:
                    datetime.strptime(value_str, "%Y-%m-%d")
                except ValueError:
                    errors.append({
                        "field_key": key,
                        "error_type": "invalid_format",
                        "message": "날짜 형식이 올바르지 않습니다 (YYYY-MM-DD)",
                    })
                    continue

            # 4. select 옵션 유효성
            if field.field_type == "select" and field.options is not None:
                valid_values = _extract_option_values(field.options)
                if valid_values is not None and value_str not in valid_values:
                    errors.append({
                        "field_key": key,
                        "error_type": "invalid_option",
                        "message": "유효하지 않은 선택지입니다",
                    })
                    continue

            # 5. validation_rule 패턴 검증
            if field.validation_rule and field.validation_rule.get("pattern"):
                pattern = field.validation_rule["pattern"]
                if not re.fullmatch(pattern, value_str):
                    errors.append({
                        "field_key": key,
                        "error_type": "pattern_mismatch",
                        "message": field.validation_rule.get(
                            "patternMessage", "형식이 올바르지 않습니다"
                        ),
                    })

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "validated_count": len(task_fields),
            "error_count": len(errors),
        }

    @staticmethod
    async def rule_evaluate(
        submitted_data: dict,
        answer_keys: dict,
        task_fields: list[TaskField],
    ) -> dict:
        """정답 비교 + 부분점수 (2단계).

        answer_keys 형식:
        - 단순: {field_key: expected_value}
        - 확장: {field_key: {"value": ..., "weight": 2.0}}

        scoring_rules.json의 field_types 규칙 적용.
        is_critical 필드는 weight × critical_field_multiplier(1.5).
        textarea는 score=null (3단계 AI 평가 대상).
        """
        field_map = {f.field_key: f for f in task_fields}
        critical_mult = WEIGHT_RULES.get("critical_field_multiplier", 1.5)

        field_results: list[dict] = []
        total_weighted = 0.0
        total_weight = 0.0
        correct_count = 0
        minor_error_count = 0
        major_error_count = 0
        scored_count = 0

        for field_key, answer_data in answer_keys.items():
            # answer_keys 값 파싱
            if isinstance(answer_data, dict) and "value" in answer_data:
                expected = answer_data["value"]
                weight = float(answer_data.get("weight", 1.0))
            else:
                expected = answer_data
                weight = 1.0

            submitted = submitted_data.get(field_key)
            field = field_map.get(field_key)
            field_type = field.field_type if field else "text"

            # textarea → AI 평가 대상, 채점 제외
            if field_type == "textarea":
                field_results.append({
                    "field_key": field_key,
                    "score": None,
                    "status": "not_scored",
                    "submitted": str(submitted) if submitted is not None else None,
                    "expected": None,
                })
                continue

            # 미제출
            submitted_str = str(submitted).strip() if submitted is not None else ""
            expected_str = str(expected).strip() if expected is not None else ""

            if submitted_str == "" and expected_str == "":
                score = 100
            elif submitted_str == "":
                score = 0
            elif "hs_code" in field_key:
                rules = SCORING_RULES.get("hs_code", _DEFAULT_FIELD_RULES["hs_code"])
                score = _score_hs_code(submitted_str, expected_str, rules)
            elif field_type in ("number", "calculated"):
                rules = SCORING_RULES.get(
                    field_type, SCORING_RULES.get("number", _DEFAULT_FIELD_RULES["number"])
                )
                score = _score_number(submitted_str, expected_str, rules)
            elif field_type == "date":
                rules = SCORING_RULES.get("date", _DEFAULT_FIELD_RULES["date"])
                score = _score_date(submitted_str, expected_str, rules)
            elif field_type == "select":
                rules = SCORING_RULES.get("select", _DEFAULT_FIELD_RULES["select"])
                score = _score_select(submitted_str, expected_str, rules)
            else:
                rules = SCORING_RULES.get("text", _DEFAULT_FIELD_RULES["text"])
                score = _score_text(submitted_str, expected_str, rules)

            # is_critical 가중치
            if field and getattr(field, "is_critical", False):
                weight *= critical_mult

            # 심각도 분류
            if score == 100:
                status = "correct"
                correct_count += 1
            elif score >= 70:
                status = "minor_error"
                minor_error_count += 1
            else:
                status = "major_error"
                major_error_count += 1

            scored_count += 1
            total_weighted += score * weight
            total_weight += weight

            field_results.append({
                "field_key": field_key,
                "score": score,
                "status": status,
                "submitted": submitted_str if submitted is not None else None,
                "expected": expected_str,
            })

        total_score = round(total_weighted / total_weight, 1) if total_weight > 0 else 0.0

        return {
            "total_score": total_score,
            "field_results": field_results,
            "scored_count": scored_count,
            "correct_count": correct_count,
            "minor_error_count": minor_error_count,
            "major_error_count": major_error_count,
        }

    @staticmethod
    async def calc_grade(auto_result: dict, rule_result: dict) -> dict:
        """등급 산출 (3단계).

        auto_result: Step 2.11 auto_validate 반환값
        rule_result: Step 2.12 rule_evaluate 반환값

        등급 결정: 총점 기반 → override 적용 (하향만 가능).
        grade_rules.json 규칙 사용, 없으면 기본값.
        """
        # 방어: None/비정상 입력 처리
        if not auto_result:
            auto_result = {"valid": True, "errors": [], "error_count": 0}
        if not rule_result:
            rule_result = {
                "total_score": 0.0, "field_results": [],
                "scored_count": 0, "correct_count": 0,
                "minor_error_count": 0, "major_error_count": 0,
            }

        total_score = rule_result.get("total_score", 0.0)
        major_error_count = rule_result.get("major_error_count", 0)
        minor_error_count = rule_result.get("minor_error_count", 0)
        correct_count = rule_result.get("correct_count", 0)

        # 1단계: 총점 기반 등급 매핑
        grade = "D"
        for letter, min_score in GRADE_THRESHOLDS:
            if total_score >= min_score:
                grade = letter
                break

        grade_before_override = grade
        overrides_applied: list[str] = []

        # summary 집계
        auto_errors = auto_result.get("error_count", 0)
        missing_required = sum(
            1 for e in auto_result.get("errors", [])
            if e.get("error_type") == "missing"
        )
        not_scored = sum(
            1 for r in rule_result.get("field_results", [])
            if r.get("status") == "not_scored"
        )

        # 2단계: override 적용 (하향만 가능, 상향 불가)

        # Rule 1: 필수필드 누락 → D등급 강제
        if missing_required > 0:
            target = GRADE_OVERRIDE_RULES.get("required_field_missing", "D")
            if _GRADE_ORDER.get(target, 3) > _GRADE_ORDER.get(grade, 3):
                overrides_applied.append(
                    f"필수필드 누락 {missing_required}건으로 {grade}→{target} 강제"
                )
                grade = target

        # Rule 2: 중대 오류 2개 이상 → C등급 상한
        if major_error_count >= 2:
            override_val = GRADE_OVERRIDE_RULES.get(
                "major_errors_2_or_more", "C_max"
            )
            if override_val == "C_max" and \
               _GRADE_ORDER.get(grade, 3) < _GRADE_ORDER.get("C", 2):
                overrides_applied.append(
                    f"중대 오류 {major_error_count}건으로 {grade}→C 하향"
                )
                grade = "C"

        # Rule 3: 중대 오류 1개 + A등급 → B등급 하향
        if major_error_count == 1 and grade == "A":
            overrides_applied.append("중대 오류 1건으로 A→B 하향")
            grade = "B"

        return {
            "grade": grade,
            "total_score": total_score,
            "grade_before_override": grade_before_override,
            "overrides_applied": overrides_applied,
            "summary": {
                "auto_errors": auto_errors,
                "missing_required": missing_required,
                "correct": correct_count,
                "minor_errors": minor_error_count,
                "major_errors": major_error_count,
                "not_scored": not_scored,
            },
        }


def _extract_option_values(options) -> set[str] | None:
    """options JSONB에서 유효한 값 목록 추출.

    지원 형식:
    - 배열: ["FOB", "CIF", "CFR"]
    - 객체 배열: [{"value": "FOB", "label": "FOB"}, ...]
    - dict with choices: {"choices": ["FOB", "CIF"]}
    - dict: {"FOB": "FOB", "CIF": "CIF 조건"}
    """
    if isinstance(options, list):
        values = set()
        for item in options:
            if isinstance(item, dict) and "value" in item:
                values.add(str(item["value"]))
            else:
                values.add(str(item))
        return values
    if isinstance(options, dict):
        # {"choices": [...]} 형식 우선 처리
        if "choices" in options and isinstance(options["choices"], list):
            return _extract_option_values(options["choices"])
        return set(str(k) for k in options.keys())
    return None
