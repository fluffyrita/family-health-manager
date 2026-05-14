from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class MemberBase(BaseModel):
    name: str
    gender: str
    birth_date: Optional[date] = None
    relationship: str
    blood_type: Optional[str] = None
    phone: Optional[str] = None
    medical_history: Optional[str] = None
    avatar_color: Optional[str] = "#4A90D9"
    height: Optional[float] = None
    weight: Optional[float] = None
    allergies: Optional[str] = None
    health_summary: Optional[str] = None
    lifestyle_habits: Optional[str] = None
    family_history: Optional[str] = None


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None
    birth_date: Optional[date] = None
    relationship: Optional[str] = None
    blood_type: Optional[str] = None
    phone: Optional[str] = None
    medical_history: Optional[str] = None
    avatar_color: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    allergies: Optional[str] = None
    health_summary: Optional[str] = None
    lifestyle_habits: Optional[str] = None
    family_history: Optional[str] = None


class MemberResponse(MemberBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MemberSummary(MemberResponse):
    record_count: int = 0
    latest_record_date: Optional[date] = None
    alert_count: int = 0
