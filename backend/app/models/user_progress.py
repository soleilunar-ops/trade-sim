import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, Index, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class UserProgress(Base):
    __tablename__ = "user_progress"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    best_grade: Mapped[str | None] = mapped_column(String(5), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    last_attempted: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("user_id", "profile_id", "task_id"),
        Index("ix_user_progress_user_profile", "user_id", "profile_id"),
    )

    user: Mapped["User"] = relationship("User", back_populates="progress")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="progress")
