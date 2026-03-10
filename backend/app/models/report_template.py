from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class ReportTemplate(Base):
    __tablename__ = "report_templates"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # 예: "APPROVAL_001"
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), nullable=False)  # approval, market_research, claim 등
    recipient: Mapped[str] = mapped_column(String(100), nullable=False)  # 수신자
    purpose: Mapped[str] = mapped_column(String(200), nullable=False)  # 목적
    template_data: Mapped[dict] = mapped_column(JSONB, nullable=False)  # 양식 구조
    feedback_approve: Mapped[str | None] = mapped_column(Text, nullable=True)
    feedback_reject: Mapped[str | None] = mapped_column(Text, nullable=True)
    feedback_revise: Mapped[str | None] = mapped_column(Text, nullable=True)
