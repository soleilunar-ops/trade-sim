from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class ProfileCreateRequest(BaseModel):
    profile_name: str
    tier: str  # ncs, large_corp, small_corp
    career_level: str  # staff, senior, manager
    industry: Optional[str] = None


class ProfileUpdateRequest(BaseModel):
    profile_name: Optional[str] = None
    tier: Optional[str] = None
    career_level: Optional[str] = None
    industry: Optional[str] = None


class ProfileResponse(BaseModel):
    id: UUID
    profile_name: str
    tier: str
    career_level: str
    industry: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProgressResponse(BaseModel):
    task_id: str
    best_grade: Optional[str]
    attempt_count: int
    last_attempted: Optional[datetime]

    model_config = {"from_attributes": True}


class ProfileProgressResponse(BaseModel):
    profile: ProfileResponse
    total_tasks: int
    completed_tasks: int
    progress: list[ProgressResponse]
