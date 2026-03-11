"""비동기 AI 평가 서비스 (3단계).

API 키가 없으면 skipped 처리. 재시도 3회 (exponential backoff).
무료 사용자 일 3회 제한 (KST 기준 리셋).
"""

import asyncio
import logging
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import async_session
from app.models.task_result import TaskResult

logger = logging.getLogger(__name__)

settings = get_settings()

# AI 평가 대상 태스크 (Phase 3+에서 확대)
AI_EVAL_TASKS: set[str] = set()

# 무료 사용자 일일 AI 평가 한도
FREE_DAILY_LIMIT = 3

MAX_RETRIES = 3


class AIEvaluator:
    """비동기 AI 평가 서비스."""

    @staticmethod
    async def can_use_ai(user_id: UUID) -> bool:
        """무료 사용자 일일 사용량 체크 (KST 기준)."""
        from zoneinfo import ZoneInfo

        kst = ZoneInfo("Asia/Seoul")
        now_kst = datetime.now(kst)
        today_start = now_kst.replace(hour=0, minute=0, second=0, microsecond=0)

        async with async_session() as db:
            result = await db.execute(
                select(func.count())
                .select_from(TaskResult)
                .where(
                    TaskResult.user_id == user_id,
                    TaskResult.ai_status.in_(["completed", "processing", "pending"]),
                    TaskResult.created_at >= today_start.astimezone(None),
                )
            )
            count = result.scalar() or 0
        return count < FREE_DAILY_LIMIT

    @staticmethod
    async def should_evaluate(task_id: str, user_id: UUID) -> bool:
        """AI 평가 대상인지 + 사용 가능한지 확인."""
        if not settings.CLAUDE_API_KEY and not settings.OPENAI_API_KEY:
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
        """실제 AI API 호출 (Phase 3에서 구현).

        현재는 placeholder — API 키가 설정되면 Claude/GPT 호출로 교체.
        """
        # TODO: Phase 3에서 실제 AI API 호출 구현
        # 현재는 기본 응답 반환
        return {
            "ai_comment": "AI 평가가 아직 구현되지 않았습니다.",
            "ai_score": None,
            "evaluated_at": datetime.utcnow().isoformat(),
        }
