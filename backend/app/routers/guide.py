from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.user_profile import UserProfile
from app.utils.deps import get_current_user
from app.services.guide_engine import GuideEngine
from sqlalchemy import select

router = APIRouter(prefix="/api/guide", tags=["guide"])


class ToggleRequest(BaseModel):
    enabled: bool


@router.get("/{task_id}/levels")
async def get_guide_levels(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """필드별 가이드 레벨 조회."""
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.user_id == current_user.id,
            UserProfile.is_active.is_(True),
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "활성 프로필이 없습니다")

    levels = await GuideEngine.get_levels(
        db, current_user.id, profile.id, task_id
    )
    return {"levels": levels, "guide_enabled": True}


@router.put("/toggle")
async def toggle_guide(
    req: ToggleRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """가이드 ON/OFF 토글 (클라이언트 측 관리, 서버는 echo)."""
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.user_id == current_user.id,
            UserProfile.is_active.is_(True),
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "활성 프로필이 없습니다")

    enabled = await GuideEngine.toggle_guide(
        db, current_user.id, profile.id, req.enabled
    )
    return {"guide_enabled": enabled}
