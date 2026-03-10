from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


class SubmitRequest(BaseModel):
    task_id: str
    sub_task_id: Optional[str] = None
    scenario_id: UUID
    session_id: Optional[UUID] = None
    submitted_data: dict[str, Any]
    time_spent_sec: Optional[int] = None


class ScoreDetail(BaseModel):
    score_auto: Optional[dict[str, Any]] = None
    score_rule: Optional[dict[str, Any]] = None
    score_ai: Optional[dict[str, Any]] = None


class SubmitResponse(BaseModel):
    id: UUID
    task_id: str
    sub_task_id: Optional[str] = None
    scenario_id: UUID
    grade: Optional[str] = None
    scores: ScoreDetail
    ai_status: str
    feedback_shown: Optional[dict[str, Any]] = None
    attempt_number: int
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskResultResponse(BaseModel):
    id: UUID
    user_id: UUID
    profile_id: UUID
    task_id: str
    sub_task_id: Optional[str] = None
    scenario_id: UUID
    session_id: Optional[UUID] = None
    submitted_data: dict[str, Any]
    score_auto: Optional[dict[str, Any]] = None
    score_rule: Optional[dict[str, Any]] = None
    score_ai: Optional[dict[str, Any]] = None
    grade: Optional[str] = None
    ai_status: str
    feedback_shown: Optional[dict[str, Any]] = None
    time_spent_sec: Optional[int] = None
    attempt_number: int
    created_at: datetime

    model_config = {"from_attributes": True}
