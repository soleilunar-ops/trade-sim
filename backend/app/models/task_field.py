import uuid
from sqlalchemy import String, Integer, Boolean, Text, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskField(Base):
    __tablename__ = "task_fields"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)  # 예: "buyer_name"
    field_label: Mapped[str] = mapped_column(String(200), nullable=False)  # 예: "Buyer (수하인)"
    field_type: Mapped[str] = mapped_column(String(30), nullable=False)  # text, number, date, select, calculated
    field_order: Mapped[int] = mapped_column(Integer, default=0)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    is_critical: Mapped[bool] = mapped_column(Boolean, default=False)  # 중대 오류 대상
    validation_rule: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # {"min":0, "max":999999}
    options: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # select 타입용 선택지
    placeholder: Mapped[str | None] = mapped_column(String(300), nullable=True)
    help_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    calculation: Mapped[str | None] = mapped_column(String(500), nullable=True)
    section: Mapped[str | None] = mapped_column(String(100), nullable=True)

    __table_args__ = (
        UniqueConstraint("task_id", "field_key"),
        Index("ix_task_fields_task_id", "task_id"),
    )

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="fields")
