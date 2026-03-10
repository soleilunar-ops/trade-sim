from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Any


class TaskFieldResponse(BaseModel):
    id: UUID
    task_id: str
    field_key: str
    field_label: str
    field_type: str
    field_order: int
    is_required: bool
    is_critical: bool
    validation_rule: Optional[dict[str, Any]] = None
    options: Optional[dict[str, Any]] = None
    placeholder: Optional[str] = None
    help_text: Optional[str] = None
    calculation: Optional[str] = None
    section: Optional[str] = None

    model_config = {"from_attributes": True}


class TaskFieldMappingResponse(BaseModel):
    id: UUID
    task_id: str
    field_key: str
    source_doc: str
    source_field: str
    highlight_color: str

    model_config = {"from_attributes": True}


class TaskGuideTextResponse(BaseModel):
    id: UUID
    task_id: str
    field_key: str
    guide_level: int
    guide_text: str

    model_config = {"from_attributes": True}


class TaskLayoutResponse(BaseModel):
    id: UUID
    task_id: str
    layout_desktop: dict[str, Any]
    layout_mobile: Optional[dict[str, Any]] = None
    panel_config: Optional[dict[str, Any]] = None

    model_config = {"from_attributes": True}


class TaskDataFlowResponse(BaseModel):
    id: UUID
    from_task_id: str
    to_task_id: str
    mapping_type: str
    field_mappings: Optional[dict[str, Any]] = None
    description: Optional[str] = None

    model_config = {"from_attributes": True}


class SubTaskResponse(BaseModel):
    id: str
    parent_task_id: str
    name: str
    description: Optional[str] = None
    sub_order: int
    scenario_template: Optional[dict[str, Any]] = None
    est_time_min: Optional[int] = None
    est_time_max: Optional[int] = None

    model_config = {"from_attributes": True}


class TaskResponse(BaseModel):
    id: str
    name: str
    name_detail: Optional[str] = None
    description: Optional[str] = None
    part: str
    chain: str
    part_order: int
    chain_order: int
    is_advanced: bool
    ai_eval_required: bool
    panels_used: Optional[list[str]] = None
    est_time_min: Optional[int] = None
    est_time_max: Optional[int] = None
    tier_diff: str
    year_diff: str
    modification: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskDetailResponse(TaskResponse):
    fields: list[TaskFieldResponse] = []
    field_mappings: list[TaskFieldMappingResponse] = []
    guide_texts: list[TaskGuideTextResponse] = []
    layouts: list[TaskLayoutResponse] = []
    data_flows: list[TaskDataFlowResponse] = []
    sub_tasks: list[SubTaskResponse] = []
