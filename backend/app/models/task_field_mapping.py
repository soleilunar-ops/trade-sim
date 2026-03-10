import uuid
from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskFieldMapping(Base):
    __tablename__ = "task_field_mappings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    source_doc: Mapped[str] = mapped_column(String(50), nullable=False)  # PI, CONTRACT, PO 등
    source_field: Mapped[str] = mapped_column(String(100), nullable=False)
    highlight_color: Mapped[str] = mapped_column(String(20), default="yellow")

    __table_args__ = (
        UniqueConstraint("task_id", "field_key"),
    )

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="field_mappings")
