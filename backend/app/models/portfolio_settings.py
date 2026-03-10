import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class PortfolioSettings(Base):
    __tablename__ = "portfolio_settings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    sections: Mapped[dict] = mapped_column(
        JSONB, nullable=False,
        server_default='[{"type":"summary","title":"업무 경험 요약"},{"type":"task_list","title":"수행한 업무 목록","show_grade":true},{"type":"best_works","title":"우수 결과물","max_items":3},{"type":"skill_radar","title":"역량 분포"}]'
    )
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="portfolio_settings")
