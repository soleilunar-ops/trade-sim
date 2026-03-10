import uuid
from sqlalchemy import String, Integer, Text, ForeignKey, UniqueConstraint, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskGuideText(Base):
    __tablename__ = "task_guide_texts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    guide_level: Mapped[int] = mapped_column(Integer, nullable=False)  # 1, 2, 3
    guide_text: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint("task_id", "field_key", "guide_level"),
        CheckConstraint("guide_level BETWEEN 1 AND 3", name="ck_guide_text_level"),
        Index("ix_task_guide_texts_task_field", "task_id", "field_key"),
    )

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="guide_texts")
