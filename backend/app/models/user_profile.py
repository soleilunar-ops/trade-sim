import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tier: Mapped[str] = mapped_column(String(20), nullable=False)  # ncs, large_corp, small_corp
    career_level: Mapped[str] = mapped_column(String(20), nullable=False)  # staff, senior, manager
    industry: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("ix_user_profiles_user_id", "user_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="profiles")
    guide_levels: Mapped[list["UserGuideLevel"]] = relationship("UserGuideLevel", back_populates="profile", cascade="all, delete-orphan")
    progress: Mapped[list["UserProgress"]] = relationship("UserProgress", back_populates="profile", cascade="all, delete-orphan")
    sessions: Mapped[list["TradeSession"]] = relationship("TradeSession", back_populates="profile")
    results: Mapped[list["TaskResult"]] = relationship("TaskResult", back_populates="profile")
