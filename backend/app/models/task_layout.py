import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskLayout(Base):
    __tablename__ = "task_layouts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, unique=True)
    layout_desktop: Mapped[dict] = mapped_column(JSONB, nullable=False)
    layout_mobile: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    panel_config: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Relationships
    task: Mapped["Task"] = relationship("Task", back_populates="layouts")
