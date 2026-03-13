"""포트폴리오 설정 관련 Pydantic 스키마."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel
from typing import Any


class PortfolioSettingsResponse(BaseModel):
    """포트폴리오 설정 응답."""

    id: UUID
    user_id: UUID
    sections: list[dict[str, Any]]
    updated_at: datetime | None

    class Config:
        from_attributes = True


class PortfolioSettingsUpdate(BaseModel):
    """포트폴리오 설정 업데이트 요청."""

    sections: list[dict[str, Any]] | None = None
