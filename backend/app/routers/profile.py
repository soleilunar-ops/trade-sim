from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.user_progress import UserProgress
from app.models.task import Task
from app.schemas.profile import (
    ProfileCreateRequest, ProfileUpdateRequest,
    ProfileResponse, ProfileProgressResponse, ProgressResponse,
)
from app.utils.deps import get_current_user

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
