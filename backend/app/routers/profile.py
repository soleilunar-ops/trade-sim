from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.user_progress import UserProgress
from app.models.task import Task
from app.models.task_result import TaskResult
from app.models.chain import Chain
from app.models.chain_task import ChainTask
from app.schemas.profile import (
    ProfileCreateRequest, ProfileUpdateRequest,
    ProfileResponse, ProfileProgressResponse, ProgressResponse,
)
from app.utils.deps import get_current_user

# 파트 → 레이더 축 매핑 (6축)
PART_CATEGORY_MAP = {
    "export_doc": "서류",
    "import_contract": "서류",
    "customs": "통관",
    "import_customs": "통관",
    "fta": "FTA",
    "import_logistics": "물류",
    "sales": "영업",
    "email": "영업",
    "payment": "회계",
    "import_settlement": "회계",
    "fx": "회계",
    "report": "영업",
    "issue": "영업",
    "advanced": "영업",
}

router = APIRouter(prefix="/api/profile", tags=["profile"])

VALID_TIERS = {"ncs", "large_corp", "small_corp"}
VALID_CAREER_LEVELS = {"staff", "senior", "manager"}


def validate_profile_fields(tier: str | None, career_level: str | None):
    if tier and tier not in VALID_TIERS:
        raise HTTPException(400, f"Invalid tier. Must be one of: {VALID_TIERS}")
    if career_level and career_level not in VALID_CAREER_LEVELS:
        raise HTTPException(400, f"Invalid career_level. Must be one of: {VALID_CAREER_LEVELS}")


@router.post("/", response_model=ProfileResponse, status_code=201)
async def create_profile(
    req: ProfileCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    validate_profile_fields(req.tier, req.career_level)

    # 프로필 수 제한 (최대 5개)
    result = await db.execute(
        select(func.count()).select_from(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    count = result.scalar()
    if count >= 5:
        raise HTTPException(400, "Maximum 5 profiles allowed")

    # 첫 프로필이면 자동으로 active
    is_first = count == 0

    profile = UserProfile(
        user_id=current_user.id,
        profile_name=req.profile_name,
        tier=req.tier,
        career_level=req.career_level,
        industry=req.industry,
        is_active=is_first,
    )
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/", response_model=list[ProfileResponse])
async def list_profiles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserProfile)
        .where(UserProfile.user_id == current_user.id)
        .order_by(UserProfile.created_at)
    )
    return result.scalars().all()


@router.put("/{profile_id}", response_model=ProfileResponse)
async def update_profile(
    profile_id: UUID,
    req: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.id == profile_id,
            UserProfile.user_id == current_user.id,
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")

    validate_profile_fields(req.tier, req.career_level)

    if req.profile_name is not None:
        profile.profile_name = req.profile_name
    if req.tier is not None:
        profile.tier = req.tier
    if req.career_level is not None:
        profile.career_level = req.career_level
    if req.industry is not None:
        profile.industry = req.industry

    await db.commit()
    await db.refresh(profile)
    return profile


@router.put("/{profile_id}/activate", response_model=ProfileResponse)
async def activate_profile(
    profile_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 해당 프로필 존재 확인
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.id == profile_id,
            UserProfile.user_id == current_user.id,
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")

    # 기존 활성 프로필 비활성화
    all_profiles = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    for p in all_profiles.scalars().all():
        p.is_active = (p.id == profile_id)

    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/{profile_id}/progress", response_model=ProfileProgressResponse)
async def get_profile_progress(
    profile_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 프로필 확인
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.id == profile_id,
            UserProfile.user_id == current_user.id,
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")

    # 전체 태스크 수
    total_result = await db.execute(select(func.count()).select_from(Task))
    total_tasks = total_result.scalar()

    # 이 프로필의 진행 현황
    progress_result = await db.execute(
        select(UserProgress).where(
            UserProgress.user_id == current_user.id,
            UserProgress.profile_id == profile_id,
        )
    )
    progress_list = progress_result.scalars().all()
    completed = sum(1 for p in progress_list if p.best_grade is not None)

    return ProfileProgressResponse(
        profile=profile,
        total_tasks=total_tasks,
        completed_tasks=completed,
        progress=[ProgressResponse.model_validate(p) for p in progress_list],
    )


# ────────────────────────────────────────
# 대시보드 집계 API (Step 6.8)
# ────────────────────────────────────────

async def _verify_profile_ownership(
    profile_id: UUID, user: User, db: AsyncSession
) -> UserProfile:
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.id == profile_id,
            UserProfile.user_id == user.id,
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")
    return profile


@router.get("/{profile_id}/stats")
async def get_profile_stats(
    profile_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """프로필 전체 통계 (대시보드 상단 카드)."""
    await _verify_profile_ownership(profile_id, current_user, db)

    total_result = await db.execute(select(func.count()).select_from(Task))
    total_tasks = total_result.scalar() or 0

    # task_results에서 집계 (해당 프로필, 등급 있는 것만)
    result = await db.execute(
        select(TaskResult).where(
            TaskResult.user_id == current_user.id,
            TaskResult.profile_id == profile_id,
            TaskResult.grade.isnot(None),
        )
    )
    results = result.scalars().all()

    # 태스크별 최고 결과만 (중복 제출 처리)
    best_by_task: dict[str, TaskResult] = {}
    for r in results:
        key = r.task_id
        if r.sub_task_id:
            key = f"{r.task_id}:{r.sub_task_id}"
        existing = best_by_task.get(key)
        score = (r.score_rule or {}).get("total_score", 0)
        existing_score = (existing.score_rule or {}).get("total_score", 0) if existing else -1
        if score > existing_score:
            best_by_task[key] = r

    bests = list(best_by_task.values())
    completed = len(bests)
    scores = [(r.score_rule or {}).get("total_score", 0) for r in bests]
    avg_score = sum(scores) / len(scores) if scores else 0
    total_time = sum(r.time_spent_sec or 0 for r in bests)

    grade_dist = {"A": 0, "B": 0, "C": 0, "D": 0}
    for r in bests:
        g = r.grade or "D"
        grade_dist[g] = grade_dist.get(g, 0) + 1

    def score_to_grade(s: float) -> str:
        if s >= 90: return "A"
        if s >= 75: return "B"
        if s >= 60: return "C"
        return "D"

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed,
        "average_score": round(avg_score, 1),
        "average_grade": score_to_grade(avg_score) if completed else "-",
        "grade_distribution": grade_dist,
        "total_time_spent": total_time // 60,  # 분 단위
        "a_grade_count": grade_dist["A"],
    }


@router.get("/{profile_id}/chain-progress")
async def get_chain_progress(
    profile_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """체인별 진행률 (대시보드 진행률 바)."""
    await _verify_profile_ownership(profile_id, current_user, db)

    # 전체 체인 + 소속 태스크
    chains_result = await db.execute(
        select(Chain).order_by(Chain.chain_order)
    )
    chains = chains_result.scalars().all()

    # 체인별 태스크 수
    chain_tasks_result = await db.execute(
        select(ChainTask.chain_id, func.count()).group_by(ChainTask.chain_id)
    )
    chain_task_counts = dict(chain_tasks_result.all())

    # 완료된 태스크
    completed_result = await db.execute(
        select(TaskResult.task_id).where(
            TaskResult.user_id == current_user.id,
            TaskResult.profile_id == profile_id,
            TaskResult.grade.isnot(None),
        ).distinct()
    )
    completed_task_ids = {row[0] for row in completed_result.all()}

    # 체인별 완료 수 계산
    chain_task_list_result = await db.execute(
        select(ChainTask.chain_id, ChainTask.task_id)
    )
    chain_task_list = chain_task_list_result.all()

    chain_completed: dict[str, int] = {}
    for chain_id, task_id in chain_task_list:
        if task_id in completed_task_ids:
            chain_completed[chain_id] = chain_completed.get(chain_id, 0) + 1

    result_chains = []
    for chain in chains:
        result_chains.append({
            "chain_id": chain.id,
            "chain_name": chain.name,
            "total": chain_task_counts.get(chain.id, 0),
            "completed": chain_completed.get(chain.id, 0),
        })

    return {"chains": result_chains}


@router.get("/{profile_id}/part-scores")
async def get_part_scores(
    profile_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """파트별 평균 점수 (대시보드 레이더 차트)."""
    await _verify_profile_ownership(profile_id, current_user, db)

    result = await db.execute(
        select(TaskResult, Task.part)
        .join(Task, TaskResult.task_id == Task.id)
        .where(
            TaskResult.user_id == current_user.id,
            TaskResult.profile_id == profile_id,
            TaskResult.grade.isnot(None),
        )
    )
    rows = result.all()

    # 카테고리별 점수 집계
    cat_scores: dict[str, list[float]] = {}
    cat_tasks: dict[str, set[str]] = {}
    for task_result, part in rows:
        cat = PART_CATEGORY_MAP.get(part, "영업")
        score = (task_result.score_rule or {}).get("total_score", 0)
        cat_scores.setdefault(cat, []).append(score)
        cat_tasks.setdefault(cat, set()).add(task_result.task_id)

    categories = ["통관", "FTA", "서류", "물류", "회계", "영업"]
    parts = []
    for cat in categories:
        scores = cat_scores.get(cat, [])
        parts.append({
            "part_name": cat,
            "average_score": round(sum(scores) / len(scores), 1) if scores else 0,
            "task_count": len(cat_tasks.get(cat, set())),
        })

    return {"parts": parts}
