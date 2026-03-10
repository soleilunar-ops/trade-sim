import re
from datetime import datetime

from app.models.task_field import TaskField


class EvaluationEngine:
    """제출 데이터 검증 엔진.

    Step 2.11: auto_validate (형식 검증)
    Step 2.12: rule_evaluate (정답 비교) — 예정
    Step 2.13: calc_grade (등급 산출) — 예정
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
                continue  # 빈 값이면 추가 검증 불필요

            # 빈 값이면 나머지 형식 검증 스킵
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

    # Step 2.12에서 추가 예정
    # @staticmethod
    # async def rule_evaluate(submitted_data, answer_keys, task_fields) -> dict: ...

    # Step 2.13에서 추가 예정
    # @staticmethod
    # async def calc_grade(auto_result, rule_result) -> dict: ...


def _extract_option_values(options) -> set[str] | None:
    """options JSONB에서 유효한 값 목록 추출.

    지원 형식:
    - 배열: ["FOB", "CIF", "CFR"]
    - 객체 배열: [{"value": "FOB", "label": "FOB"}, ...]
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
        return set(str(k) for k in options.keys())
    return None
