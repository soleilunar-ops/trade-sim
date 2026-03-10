from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional

from app.database import get_db
from app.schemas.task import (
    TaskResponse, TaskDetailResponse, TaskFieldResponse,
    TaskLayoutResponse, TaskGuideTextResponse, SubTaskResponse,
)
from app.models.task import Task
from app.models.task_field import TaskField
from app.models.task_layout import TaskLayout
from app.models.task_guide_text import TaskGuideText
from app.models.sub_task import SubTask

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("/", response_model=list[TaskResponse])
async def get_tasks(
    chain: Optional[str] = Query(None, description="체인별 필터"),
    part: Optional[str] = Query(None, description="파트별 필터"),
    is_advanced: Optional[bool] = Query(None, description="심화 태스크 필터"),
    db: AsyncSession = Depends(get_db),
):
    """태스크 목록 조회 (체인별/파트별/전체)"""
    query = select(Task)
    if chain:
        query = query.where(Task.chain == chain)
    if part:
        query = query.where(Task.part == part)
    if is_advanced is not None:
        query = query.where(Task.is_advanced == is_advanced)
    query = query.order_by(Task.chain_order, Task.part_order)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{task_id}", response_model=TaskDetailResponse)
async def get_task_detail(task_id: str, db: AsyncSession = Depends(get_db)):
    """태스크 상세 (필드+매핑+가이드+레이아웃+데이터흐름+하위태스크)"""
    result = await db.execute(
        select(Task)
        .where(Task.id == task_id)
        .options(
            selectinload(Task.fields),
            selectinload(Task.field_mappings),
            selectinload(Task.guide_texts),
            selectinload(Task.layouts),
            selectinload(Task.data_flows),
            selectinload(Task.sub_tasks),
        )
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("/{task_id}/layout", response_model=TaskLayoutResponse)
async def get_task_layout(task_id: str, db: AsyncSession = Depends(get_db)):
    """레이아웃 JSON (데스크톱+모바일)"""
    result = await db.execute(
        select(TaskLayout).where(TaskLayout.task_id == task_id)
    )
    layout = result.scalar_one_or_none()
    if not layout:
        raise HTTPException(status_code=404, detail="Layout not found")
    return layout


@router.get("/{task_id}/sub-tasks", response_model=list[SubTaskResponse])
async def get_sub_tasks(task_id: str, db: AsyncSession = Depends(get_db)):
    """하위 태스크 목록 (이메일 등)"""
    result = await db.execute(
        select(SubTask)
        .where(SubTask.parent_task_id == task_id)
        .order_by(SubTask.sub_order)
    )
    return result.scalars().all()
