from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.medication import MedicationRecord
from app.models.member import FamilyMember

router = APIRouter(prefix="/api/medications", tags=["medications"])


class MedicationCreate(BaseModel):
    member_id: int
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: bool = True
    purpose: Optional[str] = None
    notes: Optional[str] = None


class MedicationUpdate(BaseModel):
    name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None
    purpose: Optional[str] = None
    notes: Optional[str] = None


class MedicationResponse(BaseModel):
    id: int
    member_id: int
    name: str
    dosage: Optional[str]
    frequency: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]
    is_active: bool
    purpose: Optional[str]
    notes: Optional[str]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


@router.get("", response_model=list[MedicationResponse])
def list_medications(
    member_id: Optional[int] = None,
    active_only: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(MedicationRecord)
    if member_id:
        query = query.filter(MedicationRecord.member_id == member_id)
    if active_only:
        query = query.filter(MedicationRecord.is_active == True)
    records = query.order_by(MedicationRecord.created_at.desc()).all()
    return records


@router.post("", response_model=MedicationResponse, status_code=201)
def create_medication(data: MedicationCreate, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == data.member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="成员不存在")
    record = MedicationRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/{record_id}", response_model=MedicationResponse)
def update_medication(record_id: int, data: MedicationUpdate, db: Session = Depends(get_db)):
    record = db.query(MedicationRecord).filter(MedicationRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(record, key, val)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=204)
def delete_medication(record_id: int, db: Session = Depends(get_db)):
    record = db.query(MedicationRecord).filter(MedicationRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(record)
    db.commit()
