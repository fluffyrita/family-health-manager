from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Text, Float, Date, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RawReport(Base):
    __tablename__ = "raw_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("family_members.id"))
    image_path: Mapped[str] = mapped_column(String(500))
    extracted_text: Mapped[Optional[str]] = mapped_column(Text)
    parsed_data: Mapped[Optional[str]] = mapped_column(Text)
    report_type: Mapped[Optional[str]] = mapped_column(String(50))
    report_date: Mapped[Optional[date]] = mapped_column(Date)
    hospital: Mapped[Optional[str]] = mapped_column(String(100))
    processing_status: Mapped[str] = mapped_column(String(20), default="pending")
    confidence_score: Mapped[Optional[float]] = mapped_column(Float)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    member = relationship("FamilyMember", back_populates="raw_reports")
    health_records = relationship("HealthRecord", back_populates="raw_report")
