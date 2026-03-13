"""보고서 양식 관련 Pydantic 스키마."""

from pydantic import BaseModel
from typing import Any


class ReportTemplateResponse(BaseModel):
    """보고서 양식 응답."""

    id: str
    name: str
    report_type: str
    recipient: str
    purpose: str
    template_data: dict[str, Any]

    class Config:
        from_attributes = True
