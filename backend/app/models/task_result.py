import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskResult(Base):
    __tablename__ = "task_results"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    sub_task_id: Mapped[str | None] = mapped_column(String(50), ForeignKey("sub_tasks.id"), nullable=True)
    scenario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("scenarios.id"), nullable=False)
    session_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("trade_sessions.id"), nullable=True)
    submitted_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    score_auto: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 1단계 자동검증 결과
    score_rule: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 2단계 규칙채점 결과
    score_ai: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # 3단계 AI평가 결과
    grade: Mapped[str | None] = mapped_column(String(5), nullable=True)  # A, B, C, D
    ai_status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, processing, completed, skipped
    feedback_shown: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    time_spent_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("ix_task_results_user_task", "user_id", "task_id"),
        Index("ix_task_results_session", "session_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="results")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="results")
    session: Mapped["TradeSession | None"] = relationship("TradeSession", back_populates="results")
