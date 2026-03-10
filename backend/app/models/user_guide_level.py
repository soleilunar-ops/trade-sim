import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, Index, func, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class UserGuideLevel(Base):
    __tablename__ = "user_guide_levels"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    guide_level: Mapped[int] = mapped_column(Integer, default=3)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "profile_id", "task_id", "field_key"),
        CheckConstraint("guide_level BETWEEN 0 AND 3", name="ck_guide_level_range"),
        Index("ix_user_guide_levels_user_profile_task", "user_id", "profile_id", "task_id"),
    )

    user: Mapped["User"] = relationship("User", back_populates="guide_levels")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="guide_levels")
