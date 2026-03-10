import uuid
from sqlalchemy import String, Text, ForeignKey, Index, UniqueConstraint, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskDataFlow(Base):
    __tablename__ = "task_data_flows"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    to_task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    mapping_type: Mapped[str] = mapped_column(String(20), nullable=False)  # reference, compare, auto_fill, context
    field_mappings: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # {"ci.buyer": "pi.consignee"}
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("from_task_id", "to_task_id"),
        CheckConstraint("mapping_type IN ('reference','compare','auto_fill','context')", name="ck_mapping_type"),
        Index("ix_task_data_flows_from_task_id", "from_task_id"),
    )

    # Relationships
    from_task: Mapped["Task"] = relationship("Task", back_populates="data_flows", foreign_keys=[from_task_id])
