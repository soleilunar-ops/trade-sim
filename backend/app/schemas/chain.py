from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from decimal import Decimal


class ChainTaskResponse(BaseModel):
    id: UUID
    chain_id: str
    task_id: str
    step_order: int
    is_integrated: bool

    model_config = {"from_attributes": True}


class ChainResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    flow_type: str
    chain_order: int
    est_time_hours: Optional[Decimal] = None

    model_config = {"from_attributes": True}


class ChainDetailResponse(ChainResponse):
    chain_tasks: list[ChainTaskResponse] = []
