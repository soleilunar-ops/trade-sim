from sqlalchemy import String, Integer, Text, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Chain(Base):
    __tablename__ = "chains"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # 예: "export_chain2"
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    flow_type: Mapped[str] = mapped_column(String(20), nullable=False)  # export, import, common
    chain_order: Mapped[int] = mapped_column(Integer, default=0)
    est_time_hours: Mapped[float | None] = mapped_column(Numeric(3, 1), nullable=True)

    # Relationships
    chain_tasks: Mapped[list["ChainTask"]] = relationship("ChainTask", back_populates="chain", cascade="all, delete-orphan")
