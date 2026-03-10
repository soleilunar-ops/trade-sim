import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Boolean, Text, DateTime, ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Scenario(Base):
    __tablename__ = "scenarios"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    sub_task_id: Mapped[str | None] = mapped_column(String(50), ForeignKey("sub_tasks.id"), nullable=True)
    tier: Mapped[str] = mapped_column(String(20), nullable=False)  # ncs, large_corp, small_corp
    career_level: Mapped[str] = mapped_column(String(20), nullable=False)  # staff, senior, manager
    scenario_name: Mapped[str] = mapped_column(String(200), nullable=False)
    scenario_text: Mapped[str] = mapped_column(Text, nullable=False)  # 시나리오 브리핑
    industry: Mapped[str | None] = mapped_column(String(50), nullable=True)
    situation_from: Mapped[str | None] = mapped_column(String(50), nullable=True)
    time_pressure: Mapped[bool] = mapped_column(Boolean, default=False)
    difficulty: Mapped[int] = mapped_column(Integer, default=1)
    version: Mapped[str] = mapped_column(String(10), default="1.0")
    task_specific_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 태스크별 추가 데이터
    reference_docs: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 참조문서 데이터
    answer_keys: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 정답 (서버 전용!)
    events: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 이벤트 시나리오
    feedbacks: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 피드백 멘트
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("ix_scenarios_task_tier_career", "task_id", "tier", "career_level"),
    )

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="scenarios")
