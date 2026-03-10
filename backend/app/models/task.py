import uuid
from sqlalchemy import String, Integer, Text, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # 예: "CI_001"
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    part: Mapped[str] = mapped_column(String(50), nullable=False)  # export_doc, customs, fta 등
    chain_group: Mapped[str | None] = mapped_column(String(50), nullable=True)  # export_chain2, import_chainA 등
    task_order: Mapped[int] = mapped_column(Integer, default=0)
    is_advanced: Mapped[bool] = mapped_column(Boolean, default=False)  # 심화 모듈 여부
    ai_eval_required: Mapped[bool] = mapped_column(Boolean, default=False)  # AI 평가 필요 여부
    panels_used: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # ["FormPanel", "DocViewerPanel"]
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=30)

    __table_args__ = (
        Index("ix_tasks_part", "part"),
        Index("ix_tasks_chain_group", "chain_group"),
    )

    # Relationships
    fields: Mapped[list["TaskField"]] = relationship("TaskField", back_populates="task", cascade="all, delete-orphan")
    field_mappings: Mapped[list["TaskFieldMapping"]] = relationship("TaskFieldMapping", back_populates="task", cascade="all, delete-orphan")
    guide_texts: Mapped[list["TaskGuideText"]] = relationship("TaskGuideText", back_populates="task", cascade="all, delete-orphan")
    layouts: Mapped[list["TaskLayout"]] = relationship("TaskLayout", back_populates="task", cascade="all, delete-orphan")
    data_flows: Mapped[list["TaskDataFlow"]] = relationship("TaskDataFlow", back_populates="task", cascade="all, delete-orphan", foreign_keys="[TaskDataFlow.task_id]")
    sub_tasks: Mapped[list["SubTask"]] = relationship("SubTask", back_populates="task", cascade="all, delete-orphan")
    scenarios: Mapped[list["Scenario"]] = relationship("Scenario", back_populates="task")
