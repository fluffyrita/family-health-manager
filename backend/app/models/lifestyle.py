from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Float, Integer, Date, DateTime, Text, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class LifestyleRecord(Base):
    __tablename__ = "lifestyle_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("family_members.id"))
    record_date: Mapped[date] = mapped_column(Date)

    sleep_hours: Mapped[Optional[float]] = mapped_column(Float)
    sleep_quality: Mapped[Optional[int]] = mapped_column(Integer)
    bed_time: Mapped[Optional[str]] = mapped_column(String(5))
    wake_time: Mapped[Optional[str]] = mapped_column(String(5))

    exercise_type: Mapped[Optional[str]] = mapped_column(String(50))
    exercise_duration: Mapped[Optional[int]] = mapped_column(Integer)
    exercise_intensity: Mapped[Optional[str]] = mapped_column(String(20))
    steps: Mapped[Optional[int]] = mapped_column(Integer)

    meals_count: Mapped[Optional[int]] = mapped_column(Integer)
    water_intake: Mapped[Optional[int]] = mapped_column(Integer)
    diet_notes: Mapped[Optional[str]] = mapped_column(Text)

    weight: Mapped[Optional[float]] = mapped_column(Float)
    systolic_bp: Mapped[Optional[int]] = mapped_column(Integer)
    diastolic_bp: Mapped[Optional[int]] = mapped_column(Integer)
    heart_rate: Mapped[Optional[int]] = mapped_column(Integer)
    blood_sugar: Mapped[Optional[float]] = mapped_column(Float)
    temperature: Mapped[Optional[float]] = mapped_column(Float)

    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    member = relationship("FamilyMember", back_populates="lifestyle_records")

    __table_args__ = (
        UniqueConstraint("member_id", "record_date", name="uq_member_date"),
    )
