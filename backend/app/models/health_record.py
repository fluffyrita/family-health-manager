from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Float, Boolean, Integer, Date, DateTime, Text, ForeignKey, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class HealthRecord(Base):
    __tablename__ = "health_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("family_members.id"))
    metric_id: Mapped[int] = mapped_column(ForeignKey("metric_definitions.id"))
    value_numeric: Mapped[Optional[float]] = mapped_column(Float)
    value_text: Mapped[Optional[str]] = mapped_column(String(200))
    is_abnormal: Mapped[bool] = mapped_column(Boolean, default=False)
    abnormal_direction: Mapped[Optional[str]] = mapped_column(String(5))
    recorded_at: Mapped[date] = mapped_column(Date)
    source: Mapped[str] = mapped_column(String(20), default="manual")
    raw_report_id: Mapped[Optional[int]] = mapped_column(ForeignKey("raw_reports.id"))
    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    member = relationship("FamilyMember", back_populates="health_records")
    metric = relationship("MetricDefinition")
    raw_report = relationship("RawReport", back_populates="health_records")

    __table_args__ = (
        Index("ix_member_metric_date", "member_id", "metric_id", "recorded_at"),
    )
