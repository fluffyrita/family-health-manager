from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.medical_visit import MedicalVisit
from app.models.member import FamilyMember

router = APIRouter(prefix="/api/medical-visits", tags=["medical-visits"])


class VisitCreate(BaseModel):
    member_id: int
    visit_date: date
    hospital: Optional[str] = None
    department: Optional[str] = None
    doctor: Optional[str] = None
    diagnosis: Optional[str] = None
    prescription: Optional[str] = None
    cost: Optional[float] = None
    notes: Optional[str] = None


class VisitUpdate(BaseModel):
    visit_date: Optional[date] = None
    hospital: Optional[str] = None
    department: Optional[str] = None
    doctor: Optional[str] = None
    diagnosis: Optional[str] = None
    prescription: Optional[str] = None
    cost: Optional[float] = None
    notes: Optional[str] = None


class VisitResponse(BaseModel):
    id: int
    member_id: int
    visit_date: date
    hospital: Optional[str]
    department: Optional[str]
    doctor: Optional[str]
    diagnosis: Optional[str]
    prescription: Optional[str]
    cost: Optional[float]
    notes: Optional[str]
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


@router.get("", response_model=list[VisitResponse])
def list_visits(
    member_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    query = db.query(MedicalVisit)
    if member_id:
        query = query.filter(MedicalVisit.member_id == member_id)
    return query.order_by(MedicalVisit.visit_date.desc()).all()


@router.post("", response_model=VisitResponse, status_code=201)
def create_visit(data: VisitCreate, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == data.member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="成员不存在")
    record = MedicalVisit(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/{record_id}", response_model=VisitResponse)
def update_visit(record_id: int, data: VisitUpdate, db: Session = Depends(get_db)):
    record = db.query(MedicalVisit).filter(MedicalVisit.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(record, key, val)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=204)
def delete_visit(record_id: int, db: Session = Depends(get_db)):
    record = db.query(MedicalVisit).filter(MedicalVisit.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(record)
    db.commit()
