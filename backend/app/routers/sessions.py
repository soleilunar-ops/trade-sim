from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from datetime import datetime
from typing import Optional, Any

from app.database import get_db
from app.models.user import User
from app.models.user_profile import UserProfile
from app.utils.deps import get_current_user
from app.services.trade_data_manager import TradeDataManager
from app.schemas.session import SessionResponse
from sqlalchemy import select

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


class CreateSessionRequest(BaseModel):
    session_type: str = "individual"
    chain_id: Optional[str] = None


class UpdateSessionRequest(BaseModel):
    current_task_id: Optional[str] = None
    status: Optional[str] = None


class DraftSaveRequest(BaseModel):
    task_id: str
    draft_data: dict[str, Any]
    client_updated_at: Optional[datetime] = None


async def _get_active_profile(db: AsyncSession, user_id: UUID) -> UserProfile:
    result = await db.execute(
        select(UserProfile).where(
            UserProfile.user_id == user_id,
            UserProfile.is_active.is_(True),
        )
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "활성 프로필이 없습니다")
    return profile


@router.post("/")
async def create_session(
    req: CreateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """새 거래 세션 생성."""
    profile = await _get_active_profile(db, current_user.id)

    if req.session_type == "chain" and not req.chain_id:
        raise HTTPException(400, "체인 모드에는 chain_id가 필요합니다")

    session = await TradeDataManager.create_session(
        db, current_user.id, profile.id, req.session_type, req.chain_id
    )
    await db.commit()
    await db.refresh(session)

    return {
        "session_id": str(session.id),
        "session_type": session.session_type,
        "status": session.status,
    }


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """세션 상세 조회."""
    session = await TradeDataManager.get_session(db, session_id, current_user.id)
    if not session:
        raise HTTPException(404, "세션을 찾을 수 없습니다")
    return session


@router.put("/{session_id}")
async def update_session(
    session_id: UUID,
    req: UpdateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """세션 상태 업데이트."""
    session = await TradeDataManager.get_session(db, session_id, current_user.id)
    if not session:
        raise HTTPException(404, "세션을 찾을 수 없습니다")

    if req.current_task_id is not None:
        session.current_task_id = req.current_task_id
    if req.status is not None:
        session.status = req.status

    await db.commit()
    return {"session_id": str(session.id), "status": session.status}


@router.put("/{session_id}/draft")
async def save_draft(
    session_id: UUID,
    req: DraftSaveRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """자동저장."""
    result = await TradeDataManager.save_draft(
        db, session_id, current_user.id,
        req.task_id, req.draft_data, req.client_updated_at
    )
    if result.get("error") == "session_not_found":
        raise HTTPException(404, "세션을 찾을 수 없습니다")
    if result.get("error") == "conflict":
        raise HTTPException(409, detail=result)

    await db.commit()
    return result


@router.get("/{session_id}/draft")
async def get_draft(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """임시저장 복원."""
    return await TradeDataManager.get_draft(db, session_id, current_user.id)


@router.get("/{session_id}/default-data")
async def get_default_data(
    session_id: UUID,
    task_id: str = Query(..., description="태스크 ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """중간 진입 시 기본 데이터."""
    session = await TradeDataManager.get_session(db, session_id, current_user.id)
    if not session:
        raise HTTPException(404, "세션을 찾을 수 없습니다")

    data = await TradeDataManager.get_default_data(db, session_id, task_id)
    return {"default_data": data}
