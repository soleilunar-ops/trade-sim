"""비동기 AI 평가 서비스 (3단계).

Claude Haiku를 사용한 이메일/보고서 AI 첨삭 평가.
API 키가 없으면 skipped 처리. 재시도 3회 (exponential backoff).
무료 사용자 일 3회 제한 (KST 기준 리셋).
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from uuid import UUID

import anthropic
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import async_session
from app.models.task_result import TaskResult

logger = logging.getLogger(__name__)

settings = get_settings()

# AI 평가 대상 태스크
AI_EVAL_TASKS: set[str] = {
    # 이메일 (T21 — 20개 시나리오)
    "EMAIL_001",
    # 보고서
    "MARKET_001",     # T10 시장조사 보고서
    "PERF_001",       # T40 실적보고서
    "BIZ_PLAN_001",   # T44 사업계획서
}

# 무료 사용자 일일 AI 평가 한도
FREE_DAILY_LIMIT = 3

MAX_RETRIES = 3

# 루브릭 파일 로드
_RUBRIC_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "tasks"


def _load_rubric(filename: str) -> dict:
    try:
        with open(_RUBRIC_DIR / filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


_RUBRIC_EMAIL = _load_rubric("ai_rubric_email.json")
_RUBRIC_REPORT = _load_rubric("ai_rubric_report.json")

# 태스크 → 루브릭 매핑
_TASK_RUBRIC_MAP: dict[str, dict] = {
    "EMAIL_001": _RUBRIC_EMAIL,
    "MARKET_001": _RUBRIC_REPORT,
    "PERF_001": _RUBRIC_REPORT,
    "BIZ_PLAN_001": _RUBRIC_REPORT,
}

# 태스크 → 평가 유형
_TASK_TYPE_MAP: dict[str, str] = {
    "EMAIL_001": "email",
    "MARKET_001": "report",
    "PERF_001": "report",
    "BIZ_PLAN_001": "report",
}


class AIEvaluator:
    """비동기 AI 평가 서비스."""

    @staticmethod
    async def can_use_ai(user_id: UUID) -> bool:
        """무료 사용자 일일 사용량 체크 (KST 기준)."""
        from datetime import timezone, timedelta

        # KST = UTC+9
        kst_offset = timezone(timedelta(hours=9))
        now_kst = datetime.now(kst_offset)
        today_start_kst = now_kst.replace(hour=0, minute=0, second=0, microsecond=0)
        # DB는 naive UTC → KST 00:00을 UTC로 변환 (naive)
        today_start_utc = today_start_kst.astimezone(timezone.utc).replace(tzinfo=None)

        async with async_session() as db:
            result = await db.execute(
                select(func.count())
                .select_from(TaskResult)
                .where(
                    TaskResult.user_id == user_id,
                    TaskResult.ai_status.in_(["completed", "processing", "pending"]),
                    TaskResult.created_at >= today_start_utc,
                )
            )
            count = result.scalar() or 0
        return count < FREE_DAILY_LIMIT

    @staticmethod
    async def should_evaluate(task_id: str, user_id: UUID) -> bool:
        """AI 평가 대상인지 + 사용 가능한지 확인."""
        if not settings.CLAUDE_API_KEY:
            return False
        if task_id not in AI_EVAL_TASKS:
            return False
        return await AIEvaluator.can_use_ai(user_id)

    @staticmethod
    async def run_evaluation(result_id: UUID) -> None:
        """백그라운드에서 AI 평가 실행 (재시도 3회)."""
        async with async_session() as db:
            # 상태 → processing
            res = await db.execute(
                select(TaskResult).where(TaskResult.id == result_id)
            )
            task_result = res.scalar_one_or_none()
            if not task_result:
                return

            task_result.ai_status = "processing"
            await db.commit()

            # 재시도 로직
            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    ai_score = await AIEvaluator._call_ai_api(
                        task_result.task_id,
                        task_result.submitted_data,
                        task_result.score_auto,
                        task_result.score_rule,
                    )

                    task_result.score_ai = ai_score
                    task_result.ai_status = "completed"
                    await db.commit()
                    logger.info(
                        "AI evaluation completed for result %s", result_id
                    )
                    return

                except Exception as e:
                    wait = 2**attempt  # exponential backoff: 2, 4, 8초
                    logger.warning(
                        "AI evaluation attempt %d/%d failed for %s: %s. Retry in %ds",
                        attempt,
                        MAX_RETRIES,
                        result_id,
                        str(e),
                        wait,
                    )
                    if attempt < MAX_RETRIES:
                        await asyncio.sleep(wait)

            # 3회 모두 실패
            task_result.ai_status = "failed"
            await db.commit()
            logger.error("AI evaluation failed after %d retries for %s", MAX_RETRIES, result_id)

    @staticmethod
    async def _call_ai_api(
        task_id: str,
        submitted_data: dict,
        score_auto: dict | None,
        score_rule: dict | None,
    ) -> dict:
        """Claude Haiku API를 호출하여 AI 평가 수행."""
        task_type = _TASK_TYPE_MAP.get(task_id, "email")
        rubric = _TASK_RUBRIC_MAP.get(task_id, _RUBRIC_EMAIL)

        system_prompt = AIEvaluator._build_system_prompt(task_type, rubric)
        user_content = AIEvaluator._build_user_content(task_type, submitted_data, score_rule)

        result = await AIEvaluator._call_claude(system_prompt, user_content)

        result["task_type"] = task_type
        result["evaluated_at"] = datetime.utcnow().isoformat()

        return result

    @staticmethod
    def _build_system_prompt(task_type: str, rubric: dict) -> str:
        """Claude에 보낼 시스템 프롬프트 생성."""
        categories = rubric.get("categories", {})
        rubric_text = ""
        for key, cat in categories.items():
            rubric_text += f"\n### {cat['label']} (배점: {cat['weight']}점)\n"
            for score, desc in sorted(cat.get("levels", {}).items(), key=lambda x: int(x[0]), reverse=True):
                rubric_text += f"  {score}점: {desc}\n"

        if task_type == "email":
            return f"""당신은 무역 실무 이메일 첨삭 전문가입니다.
아래 루브릭에 따라 영문 무역 이메일을 평가하세요.
각 항목을 1~5점으로 채점하고, 구체적인 개선점을 한국어로 알려주세요.

## 평가 루브릭
{rubric_text}

## 응답 형식
반드시 아래 JSON 형식으로만 응답하세요. JSON 외 다른 텍스트는 포함하지 마세요.
{{
  "scores": {{
    "grammar": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}},
    "terminology": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}},
    "tone": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}},
    "completeness": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}}
  }},
  "total_score": 0~100,
  "overall_feedback": "전체 평가 요약 (한국어, 직장 대화체)",
  "improvement_points": ["개선점1", "개선점2", "개선점3"]
}}

total_score 계산: 각 항목의 (점수/5) × 배점의 합.
피드백은 한국어 직장 대화체로 작성. "학습/실습/훈련" 대신 "업무/확인/준비/처리" 사용."""
        else:
            return f"""당신은 무역 실무 보고서 평가 전문가입니다.
아래 루브릭에 따라 보고서를 평가하세요.
각 항목을 1~5점으로 채점하고, 구체적인 피드백을 한국어 직장 대화체로 제공하세요.

## 평가 루브릭
{rubric_text}

## 응답 형식
반드시 아래 JSON 형식으로만 응답하세요. JSON 외 다른 텍스트는 포함하지 마세요.
{{
  "scores": {{
    "logic": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}},
    "data_usage": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}},
    "format": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}},
    "feasibility": {{"score": 1~5, "comment": "구체적 피드백 (한국어)"}}
  }},
  "total_score": 0~100,
  "overall_feedback": "전체 평가 요약 (한국어, 직장 대화체)",
  "improvement_points": ["개선점1", "개선점2", "개선점3"]
}}

total_score 계산: 각 항목의 (점수/5) × 배점의 합.
피드백은 한국어 직장 대화체로 작성. "학습/실습/훈련" 대신 "업무/확인/준비/처리" 사용."""

    @staticmethod
    def _build_user_content(task_type: str, submitted_data: dict, score_rule: dict | None) -> str:
        """평가 대상 콘텐츠를 문자열로 변환."""
        if task_type == "email":
            subject = submitted_data.get("subject", submitted_data.get("email_subject", ""))
            body = submitted_data.get("body", submitted_data.get("email_body", ""))
            to = submitted_data.get("to", submitted_data.get("email_to", ""))

            content = f"## 평가 대상 이메일\n\nTo: {to}\nSubject: {subject}\n\n{body}"
        else:
            # 보고서: submitted_data의 모든 필드를 텍스트로 변환
            parts = ["## 평가 대상 보고서\n"]
            for key, value in submitted_data.items():
                if value and str(value).strip():
                    parts.append(f"### {key}\n{value}\n")
            content = "\n".join(parts)

        # 규칙 기반 채점 결과 참조 (있으면)
        if score_rule:
            rule_summary = json.dumps(score_rule, ensure_ascii=False, indent=2)
            content += f"\n\n## 참고: 규칙 기반 채점 결과\n```json\n{rule_summary}\n```"

        return content

    @staticmethod
    async def _call_claude(system_prompt: str, user_content: str) -> dict:
        """Claude API 호출.

        model: claude-3-5-haiku-latest
        max_tokens: 1024
        temperature: 0.3 (채점 일관성)
        """
        client = anthropic.AsyncAnthropic(api_key=settings.CLAUDE_API_KEY)

        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=1024,
            temperature=0.3,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_content}
            ],
        )

        # 응답에서 텍스트 추출
        response_text = ""
        for block in response.content:
            if block.type == "text":
                response_text += block.text

        # JSON 파싱 시도
        try:
            # JSON 블록이 ```json ... ``` 안에 있을 수 있음
            json_text = response_text.strip()
            if json_text.startswith("```"):
                json_text = json_text.split("\n", 1)[1]  # ```json 제거
                json_text = json_text.rsplit("```", 1)[0]  # ``` 제거

            result = json.loads(json_text.strip())

            # 필수 필드 검증
            if "scores" not in result or "total_score" not in result:
                raise ValueError("Missing required fields in AI response")

            return result

        except (json.JSONDecodeError, ValueError) as e:
            logger.warning("AI 응답 JSON 파싱 실패: %s — raw: %s", str(e), response_text[:200])
            # 파싱 실패 시 기본 응답
            return {
                "scores": {},
                "total_score": 0,
                "overall_feedback": response_text[:500] if response_text else "AI 평가 응답 파싱 실패",
                "improvement_points": [],
                "parse_error": True,
            }
