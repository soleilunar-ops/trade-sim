import uuid
from sqlalchemy import String, Integer, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class ChainTask(Base):
    __tablename__ = "chain_tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chain_id: Mapped[str] = mapped_column(String(50), ForeignKey("chains.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    is_integrated: Mapped[bool] = mapped_column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint("chain_id", "task_id"),
    )

    # Relationships
    chain: Mapped["Chain"] = relationship("Chain", back_populates="chain_tasks")
    task: Mapped["Task"] = relationship("Task")
