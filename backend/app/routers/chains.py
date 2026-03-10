from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.schemas.chain import ChainResponse, ChainTaskResponse
from app.schemas.task import TaskDataFlowResponse
from app.models.chain import Chain
from app.models.chain_task import ChainTask
from app.models.task_data_flow import TaskDataFlow

router = APIRouter(prefix="/api/chains", tags=["chains"])


@router.get("/", response_model=list[ChainResponse])
async def get_chains(db: AsyncSession = Depends(get_db)):
    """체인 목록"""
    result = await db.execute(select(Chain).order_by(Chain.chain_order))
    return result.scalars().all()


@router.get("/{chain_id}", response_model=ChainResponse)
async def get_chain(chain_id: str, db: AsyncSession = Depends(get_db)):
    """체인 상세"""
    result = await db.execute(select(Chain).where(Chain.id == chain_id))
    chain = result.scalar_one_or_none()
    if not chain:
        raise HTTPException(status_code=404, detail="Chain not found")
    return chain


@router.get("/{chain_id}/tasks", response_model=list[ChainTaskResponse])
async def get_chain_tasks(chain_id: str, db: AsyncSession = Depends(get_db)):
    """체인 내 태스크 순서"""
    result = await db.execute(
        select(ChainTask)
        .where(ChainTask.chain_id == chain_id)
        .order_by(ChainTask.step_order)
    )
    return result.scalars().all()


@router.get("/{chain_id}/data-flows", response_model=list[TaskDataFlowResponse])
async def get_chain_data_flows(chain_id: str, db: AsyncSession = Depends(get_db)):
    """체인 내 태스크 간 데이터 흐름"""
    task_result = await db.execute(
        select(ChainTask.task_id).where(ChainTask.chain_id == chain_id)
    )
    task_ids = [row[0] for row in task_result.all()]
    if not task_ids:
        return []

    flow_result = await db.execute(
        select(TaskDataFlow).where(
            TaskDataFlow.from_task_id.in_(task_ids),
            TaskDataFlow.to_task_id.in_(task_ids),
        )
    )
    return flow_result.scalars().all()
