from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.task_field import TaskField
from app.models.task_result import TaskResult
from app.models.user_progress import UserProgress
from app.utils.deps import get_current_user
from app.services.scenario_engine import ScenarioEngine
from app.services.evaluation_engine import EvaluationEngine
from app.services.feedback_generator import FeedbackGenerator
from app.services.guide_engine import GuideEngine
from app.services.trade_data_manager import TradeDataManager
from app.services.ai_evaluator import AIEvaluator
from app.schemas.submit import SubmitRequest

router = APIRouter(prefix="/api/submit", tags=["submit"])

_GRADE_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3}


def _strip_expected(rule_result: dict) -> dict:
    """score_rule의 field_results에서 expected 필드 제거 (보안)."""
    cleaned = dict(rule_result)
    if "field_results" in cleaned:
        cleaned["field_results"] = [
            {k: v for k, v in fr.items() if k != "expected"}
            for fr in cleaned["field_results"]
        ]
    return cleaned


@router.post("/{task_id}")
async def submit_task(
    task_id: str,
    req: SubmitRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """제출 처리: auto_validate → rule_evaluate → calc_grade → feedback."""

    # 1. 활성 프로필 조회
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.user_id == current_user.id,
            UserProfile.is_active.is_(True),
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "활성 프로필이 없습니다")

    # 2. 시나리오 로딩 (answer_keys 포함 — 서버 내부용)
    scenario = await ScenarioEngine.load_by_id(db, req.scenario_id)
    if not scenario:
        raise HTTPException(404, "시나리오를 찾을 수 없습니다")

    # 3. task_fields 조회
    result = await db.execute(
        select(TaskField).where(TaskField.task_id == task_id)
    )
    task_fields = result.scalars().all()

    # 4. 채점 파이프라인
    auto_result = await EvaluationEngine.auto_validate(
        req.submitted_data, task_fields
    )

    answer_keys = scenario.answer_keys or {}
    rule_result = await EvaluationEngine.rule_evaluate(
        req.submitted_data, answer_keys, task_fields
    )

    grade_result = await EvaluationEngine.calc_grade(auto_result, rule_result)

    feedback_result = await FeedbackGenerator.select(
        scenario.feedbacks, grade_result["grade"], auto_result, rule_result
    )

    # 5. attempt_number 계산
    count_result = await db.execute(
        select(func.count()).select_from(TaskResult).where(
            TaskResult.user_id == current_user.id,
            TaskResult.profile_id == profile.id,
            TaskResult.task_id == task_id,
        )
    )
    attempt_number = (count_result.scalar() or 0) + 1

    # 6. task_results 저장 (expected 제거)
    score_rule_clean = _strip_expected(rule_result)

    # AI 평가 대상 판정
    use_ai = await AIEvaluator.should_evaluate(task_id, current_user.id)
    initial_ai_status = "pending" if use_ai else "skipped"

    task_result = TaskResult(
        user_id=current_user.id,
        profile_id=profile.id,
        task_id=task_id,
        sub_task_id=req.sub_task_id,
        scenario_id=req.scenario_id,
        session_id=req.session_id,
        submitted_data=req.submitted_data,
        grade=grade_result["grade"],
        score_auto=auto_result,
        score_rule=score_rule_clean,
        score_ai=None,
        ai_status=initial_ai_status,
        feedback_shown=feedback_result["feedback"],
        time_spent_sec=req.time_spent_sec,
        attempt_number=attempt_number,
    )
    db.add(task_result)

    # 7. user_progress upsert
    prog_result = await db.execute(
        select(UserProgress).where(
            UserProgress.user_id == current_user.id,
            UserProgress.profile_id == profile.id,
            UserProgress.task_id == task_id,
        )
    )
    progress = prog_result.scalar_one_or_none()

    new_grade = grade_result["grade"]
    if progress:
        progress.attempt_count += 1
        progress.last_attempted = datetime.utcnow()
        # best_grade 갱신 (A > B > C > D, 낮은 order가 더 좋음)
        old_order = _GRADE_ORDER.get(progress.best_grade, 99)
        new_order = _GRADE_ORDER.get(new_grade, 99)
        if new_order < old_order:
            progress.best_grade = new_grade
    else:
        progress = UserProgress(
            user_id=current_user.id,
            profile_id=profile.id,
            task_id=task_id,
            best_grade=new_grade,
            attempt_count=1,
            last_attempted=datetime.utcnow(),
        )
        db.add(progress)

    # 가이드 레벨 업데이트 (Step 2.16)
    await GuideEngine.update_levels(
        db, current_user.id, profile.id, task_id, auto_result, rule_result
    )

    # trade_data 업데이트 (Step 2.17, 체인 모드)
    if req.session_id:
        await TradeDataManager.update_trade_data(
            db, req.session_id, task_id, req.submitted_data
        )

    await db.commit()
    await db.refresh(task_result)

    # 8. AI 평가 백그라운드 시작
    if use_ai:
        background_tasks.add_task(AIEvaluator.run_evaluation, task_result.id)

    # 9. 응답 — answer_keys, expected 절대 미포함
    return {
        "result_id": str(task_result.id),
        "grade": grade_result["grade"],
        "total_score": grade_result["total_score"],
        "feedback": feedback_result["feedback"],
        "error_summary": feedback_result["error_summary"],
        "needs_revision": feedback_result["needs_revision"],
        "ai_status": initial_ai_status,
        "score_summary": grade_result["summary"],
    }


@router.get("/{result_id}/ai-status")
async def get_ai_status(
    result_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """AI 평가 상태 폴링 (현재는 항상 skipped)."""
    result = await db.execute(
        select(TaskResult).where(
            TaskResult.id == result_id,
            TaskResult.user_id == current_user.id,
        )
    )
    task_result = result.scalar_one_or_none()
    if not task_result:
        raise HTTPException(404, "결과를 찾을 수 없습니다")

    return {
        "ai_status": task_result.ai_status,
        "score_ai": task_result.score_ai,
    }
