from typing import Optional

from sqlalchemy import String, Text, Integer, Float, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class HealthCategory(Base):
    __tablename__ = "health_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    name_en: Mapped[str] = mapped_column(String(50))
    description: Mapped[Optional[str]] = mapped_column(Text)
    display_order: Mapped[int] = mapped_column(Integer, default=0)

    metrics = relationship("MetricDefinition", back_populates="category", cascade="all,delete-orphan")


class MetricDefinition(Base):
    __tablename__ = "metric_definitions"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("health_categories.id"))
    name: Mapped[str] = mapped_column(String(100))
    name_en: Mapped[str] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(String(30), default="")
    reference_low: Mapped[Optional[float]] = mapped_column(Float)
    reference_high: Mapped[Optional[float]] = mapped_column(Float)
    reference_text: Mapped[Optional[str]] = mapped_column(String(100))
    data_type: Mapped[str] = mapped_column(String(20), default="numeric")
    gender_specific: Mapped[bool] = mapped_column(Boolean, default=False)
    ref_low_male: Mapped[Optional[float]] = mapped_column(Float)
    ref_high_male: Mapped[Optional[float]] = mapped_column(Float)
    ref_low_female: Mapped[Optional[float]] = mapped_column(Float)
    ref_high_female: Mapped[Optional[float]] = mapped_column(Float)
    display_order: Mapped[int] = mapped_column(Integer, default=0)

    category = relationship("HealthCategory", back_populates="metrics")
