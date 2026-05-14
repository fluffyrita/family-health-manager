from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Float, Text, Date, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship as sa_relationship

from app.database import Base


class FamilyMember(Base):
    __tablename__ = "family_members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    gender: Mapped[str] = mapped_column(String(10))
    birth_date: Mapped[Optional[date]] = mapped_column(Date)
    relationship: Mapped[str] = mapped_column(String(30))
    blood_type: Mapped[Optional[str]] = mapped_column(String(5))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    medical_history: Mapped[Optional[str]] = mapped_column(Text)
    avatar_color: Mapped[Optional[str]] = mapped_column(String(7), default="#4A90D9")
    height: Mapped[Optional[float]] = mapped_column(Float)
    weight: Mapped[Optional[float]] = mapped_column(Float)
    allergies: Mapped[Optional[str]] = mapped_column(Text)
    health_summary: Mapped[Optional[str]] = mapped_column(Text)
    lifestyle_habits: Mapped[Optional[str]] = mapped_column(Text)
    family_history: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    health_records = sa_relationship("HealthRecord", back_populates="member", cascade="all,delete-orphan")
    lifestyle_records = sa_relationship("LifestyleRecord", back_populates="member", cascade="all,delete-orphan")
    raw_reports = sa_relationship("RawReport", back_populates="member", cascade="all,delete-orphan")
    medications = sa_relationship("MedicationRecord", back_populates="member", cascade="all,delete-orphan")
    medical_visits = sa_relationship("MedicalVisit", back_populates="member", cascade="all,delete-orphan")
    documents = sa_relationship("MedicalDocument", back_populates="member", cascade="all,delete-orphan")
    medical_plans = sa_relationship("MedicalPlan", back_populates="member", cascade="all,delete-orphan")
    imaging_reports = sa_relationship("ImagingReport", back_populates="member", cascade="all,delete-orphan")
