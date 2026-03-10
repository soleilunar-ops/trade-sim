from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


class ScenarioPublic(BaseModel):
    """클라이언트에 노출되는 시나리오 스키마. answer_keys 절대 미포함."""
    id: UUID
    task_id: str
    sub_task_id: Optional[str] = None
    tier: str
    career_level: str
    scenario_name: str
    scenario_text: str
    industry: Optional[str] = None
    situation_from: Optional[str] = None
    time_pressure: bool
    difficulty: int
    version: str
    task_specific_data: Optional[dict[str, Any]] = None
    reference_docs: Optional[dict[str, Any]] = None
    events: Optional[dict[str, Any]] = None
    feedbacks: Optional[dict[str, Any]] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ScenarioFull(ScenarioPublic):
    """서버 내부 전용. 채점 시에만 사용. 라우터에서 절대 반환하지 말 것."""
    answer_keys: Optional[dict[str, Any]] = None
