_GRADE_FEEDBACK_MAP = {
    "A": "normal",
    "B": "minor_error",
    "C": "major_error",
    "D": "major_error",
}

_DEFAULT_FEEDBACKS = {
    "normal": {"from": "시스템", "text": "제출이 완료되었습니다."},
    "minor_error": {"from": "시스템", "text": "일부 항목을 확인해주세요."},
    "major_error": {"from": "시스템", "text": "수정이 필요한 항목이 있습니다."},
}

_MAX_INCORRECT_DISPLAY = 3


class FeedbackGenerator:
    """채점 결과 기반 피드백 선택 + 오류 요약 서비스.

    scenarios.feedbacks JSONB 구조:
    {normal: {from, text}, minor_error: {from, text}, major_error: {from, text}}
    """

    @staticmethod
    async def select(
        feedbacks: dict | None,
        grade: str,
        auto_result: dict,
        rule_result: dict,
    ) -> dict:
        """등급·오류 정보로 피드백 멘트 선택 + 오류 요약 생성."""
        # 방어: None 입력
        if not auto_result:
            auto_result = {"errors": [], "error_count": 0}
        if not rule_result:
            rule_result = {"field_results": []}

        # --- 1. 등급 → 피드백 매핑 ---
        fb_type = _GRADE_FEEDBACK_MAP.get(grade, "major_error")
        fb_data = None
        if feedbacks and isinstance(feedbacks, dict):
            fb_data = feedbacks.get(fb_type)
        if not fb_data or not isinstance(fb_data, dict):
            fb_data = _DEFAULT_FEEDBACKS[fb_type]

        feedback = {
            "from": fb_data.get("from", "시스템"),
            "text": fb_data.get("text", ""),
            "type": fb_type,
        }

        # --- 2. 오류 필드 요약 ---
        missing_fields: list[str] = []
        format_errors: list[str] = []
        for err in auto_result.get("errors", []):
            etype = err.get("error_type")
            fk = err.get("field_key", "")
            if etype == "missing":
                missing_fields.append(fk)
            else:
                format_errors.append(fk)

        incorrect_fields: list[dict] = []
        for fr in rule_result.get("field_results", []):
            status = fr.get("status")
            if status in ("minor_error", "major_error"):
                incorrect_fields.append({
                    "field_key": fr.get("field_key", ""),
                    "status": status,
                })

        total_error_count = (
            len(missing_fields) + len(format_errors) + len(incorrect_fields)
        )

        # 최대 3개까지만 표시
        displayed = incorrect_fields[:_MAX_INCORRECT_DISPLAY]

        error_summary = {
            "missing_fields": missing_fields,
            "format_errors": format_errors,
            "incorrect_fields": displayed,
            "total_error_count": total_error_count,
        }

        # --- 3. 재수정 필요 여부 ---
        needs_revision = grade in ("C", "D")

        return {
            "feedback": feedback,
            "error_summary": error_summary,
            "needs_revision": needs_revision,
        }
