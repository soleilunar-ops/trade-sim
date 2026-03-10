from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import uuid

from app.database import get_db
from app.schemas.scenario import ScenarioPublic
from app.models.scenario import Scenario

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])


# --- detail 라우트를 /{task_id}보다 먼저 정의 (경로 충돌 방지) ---

@router.get("/detail/{scenario_id}", response_model=ScenarioPublic)
async def get_scenario_detail(
    scenario_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """시나리오 상세 (answer_keys 절대 제외!)"""
    result = await db.execute(
        select(Scenario).where(Scenario.id == scenario_id)
    )
    scenario = result.scalar_one_or_none()
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return scenario


@router.get("/detail/{scenario_id}/refs")
async def get_scenario_refs(
    scenario_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """참조문서 데이터"""
    result = await db.execute(
        select(Scenario).where(Scenario.id == scenario_id)
    )
    scenario = result.scalar_one_or_none()
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return {"reference_docs": scenario.reference_docs}


# --- 태스크별 시나리오 조회 ---

@router.get("/{task_id}", response_model=list[ScenarioPublic])
async def get_scenarios_for_task(
    task_id: str,
    tier: Optional[str] = Query(None, description="ncs/large_corp/small_corp"),
    career_level: Optional[str] = Query(None, description="staff/senior/manager"),
    db: AsyncSession = Depends(get_db),
):
    """태스크에 매칭되는 시나리오 목록 (answer_keys 절대 제외!)"""
    query = select(Scenario).where(Scenario.task_id == task_id)
    if tier:
        query = query.where(Scenario.tier == tier)
    if career_level:
        query = query.where(Scenario.career_level == career_level)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{task_id}/sub/{sub_id}", response_model=list[ScenarioPublic])
async def get_sub_task_scenarios(
    task_id: str,
    sub_id: str,
    tier: Optional[str] = Query(None),
    career_level: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """하위 태스크 시나리오 (이메일 등)"""
    query = select(Scenario).where(
        Scenario.task_id == task_id,
        Scenario.sub_task_id == sub_id,
    )
    if tier:
        query = query.where(Scenario.tier == tier)
    if career_level:
        query = query.where(Scenario.career_level == career_level)
    result = await db.execute(query)
    return result.scalars().all()
