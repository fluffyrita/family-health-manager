from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.lifestyle import LifestyleRecord
from app.models.member import FamilyMember

router = APIRouter(prefix="/api/lifestyle", tags=["lifestyle"])


class LifestyleBase(BaseModel):
    member_id: int
    record_date: date
    sleep_hours: Optional[float] = None
    sleep_quality: Optional[int] = None
    bed_time: Optional[str] = None
    wake_time: Optional[str] = None
    exercise_type: Optional[str] = None
    exercise_duration: Optional[int] = None
    exercise_intensity: Optional[str] = None
    steps: Optional[int] = None
    meals_count: Optional[int] = None
    water_intake: Optional[int] = None
    diet_notes: Optional[str] = None
    weight: Optional[float] = None
    systolic_bp: Optional[int] = None
    diastolic_bp: Optional[int] = None
    heart_rate: Optional[int] = None
    blood_sugar: Optional[float] = None
    temperature: Optional[float] = None
    notes: Optional[str] = None


class LifestyleResponse(LifestyleBase):
    id: int

    model_config = {"from_attributes": True}


@router.get("", response_model=list[LifestyleResponse])
def list_lifestyle(
    member_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = Query(default=30, le=365),
    db: Session = Depends(get_db),
):
    query = db.query(LifestyleRecord)
    if member_id:
        query = query.filter(LifestyleRecord.member_id == member_id)
    if start_date:
        query = query.filter(LifestyleRecord.record_date >= start_date)
    if end_date:
        query = query.filter(LifestyleRecord.record_date <= end_date)
    return query.order_by(LifestyleRecord.record_date.desc()).limit(limit).all()


@router.post("", response_model=LifestyleResponse, status_code=201)
def create_or_update_lifestyle(data: LifestyleBase, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == data.member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="Invalid member_id")

    existing = db.query(LifestyleRecord).filter(
        LifestyleRecord.member_id == data.member_id,
        LifestyleRecord.record_date == data.record_date,
    ).first()

    if existing:
        for field, value in data.model_dump(exclude_unset=True).items():
            if value is not None:
                setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing

    record = LifestyleRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=204)
def delete_lifestyle(record_id: int, db: Session = Depends(get_db)):
    record = db.query(LifestyleRecord).filter(LifestyleRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()
