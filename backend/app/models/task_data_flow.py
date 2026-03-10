import uuid
from sqlalchemy import String, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskDataFlow(Base):
    __tablename__ = "task_data_flows"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    source_task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    mapping_type: Mapped[str] = mapped_column(String(20), nullable=False)  # reference, compare, auto_fill, context
    field_mappings: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # {"ci.buyer": "pi.consignee"}

    __table_args__ = (
        Index("ix_task_data_flows_task_id", "task_id"),
    )

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="data_flows", foreign_keys=[task_id])
