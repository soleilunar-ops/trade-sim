import uuid
from datetime import datetime, date
from sqlalchemy import String, Boolean, Integer, Date, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    oauth_provider: Mapped[str | None] = mapped_column(String(20), nullable=True)  # google, kakao
    oauth_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_eval_count_today: Mapped[int] = mapped_column(Integer, default=0)
    ai_eval_reset_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    profiles: Mapped[list["UserProfile"]] = relationship("UserProfile", back_populates="user", cascade="all, delete-orphan")
    sessions: Mapped[list["TradeSession"]] = relationship("TradeSession", back_populates="user", cascade="all, delete-orphan")
    results: Mapped[list["TaskResult"]] = relationship("TaskResult", back_populates="user", cascade="all, delete-orphan")
    guide_levels: Mapped[list["UserGuideLevel"]] = relationship("UserGuideLevel", back_populates="user", cascade="all, delete-orphan")
    progress: Mapped[list["UserProgress"]] = relationship("UserProgress", back_populates="user", cascade="all, delete-orphan")
    portfolio_settings: Mapped[list["PortfolioSettings"]] = relationship("PortfolioSettings", back_populates="user", cascade="all, delete-orphan")
