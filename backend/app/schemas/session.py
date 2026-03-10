from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


class SessionCreateRequest(BaseModel):
    profile_id: UUID
    chain_id: Optional[str] = None
    task_id: Optional[str] = None
    session_type: str = "individual"


class DraftSaveRequest(BaseModel):
    draft_data: dict[str, Any]
    draft_task_id: str


class SessionResponse(BaseModel):
    id: UUID
    user_id: UUID
    profile_id: UUID
    chain_id: Optional[str] = None
    current_task_id: Optional[str] = None
    session_type: str
    trade_data: Optional[dict[str, Any]] = None
    draft_data: Optional[dict[str, Any]] = None
    draft_task_id: Optional[str] = None
    draft_updated_at: Optional[datetime] = None
    status: str
    current_step: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SessionListResponse(BaseModel):
    id: UUID
    profile_id: UUID
    chain_id: Optional[str] = None
    current_task_id: Optional[str] = None
    session_type: str
    status: str
    current_step: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
