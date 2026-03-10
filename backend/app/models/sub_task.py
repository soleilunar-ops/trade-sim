import uuid
from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class SubTask(Base):
    __tablename__ = "sub_tasks"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # 예: "EMAIL_SUB_01"
    parent_task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    sub_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    scenario_template: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    est_time_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    est_time_max: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="sub_tasks", foreign_keys=[parent_task_id])
