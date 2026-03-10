import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TradeSession(Base):
    __tablename__ = "trade_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id"), nullable=False)
    chain_id: Mapped[str | None] = mapped_column(String(50), ForeignKey("chains.id"), nullable=True)
    current_task_id: Mapped[str | None] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=True)
    session_type: Mapped[str] = mapped_column(String(20), nullable=False, default="individual")
    trade_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 거래 데이터 객체
    draft_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 자동저장 임시 데이터
    draft_task_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    draft_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active, completed, abandoned
    current_step: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("ix_trade_sessions_user_id", "user_id"),
        Index("ix_trade_sessions_user_profile", "user_id", "profile_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="sessions")
    results: Mapped[list["TaskResult"]] = relationship("TaskResult", back_populates="session")
