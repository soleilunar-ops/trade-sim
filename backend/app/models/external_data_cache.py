import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Index, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class ExternalDataCache(Base):
    __tablename__ = "external_data_cache"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    data_type: Mapped[str] = mapped_column(String(50), nullable=False)  # exchange_rate, hs_code, fta_psr 등
    data_key: Mapped[str] = mapped_column(String(200), nullable=False)  # 예: "USD", "8471.30"
    data_value: Mapped[dict] = mapped_column(JSONB, nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        UniqueConstraint("data_type", "data_key"),
        Index("ix_external_data_type_key", "data_type", "data_key"),
    )
