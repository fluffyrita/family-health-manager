from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.member import FamilyMember
from app.models.health_record import HealthRecord
from app.schemas.member import MemberCreate, MemberUpdate, MemberResponse, MemberSummary

router = APIRouter(prefix="/api/members", tags=["members"])


@router.get("", response_model=list[MemberSummary])
def list_members(db: Session = Depends(get_db)):
    members = db.query(FamilyMember).order_by(FamilyMember.created_at).all()
    result = []
    for m in members:
        record_count = db.query(func.count(HealthRecord.id)).filter(HealthRecord.member_id == m.id).scalar()
        latest_date = db.query(func.max(HealthRecord.recorded_at)).filter(HealthRecord.member_id == m.id).scalar()
        alert_count = db.query(func.count(HealthRecord.id)).filter(
            HealthRecord.member_id == m.id, HealthRecord.is_abnormal == True
        ).scalar()
        summary = MemberSummary(
            id=m.id,
            name=m.name,
            gender=m.gender,
            birth_date=m.birth_date,
            relationship=m.relationship,
            blood_type=m.blood_type,
            phone=m.phone,
            medical_history=m.medical_history,
            avatar_color=m.avatar_color,
            height=m.height,
            weight=m.weight,
            allergies=m.allergies,
            health_summary=m.health_summary,
            lifestyle_habits=m.lifestyle_habits,
            family_history=m.family_history,
            created_at=m.created_at,
            updated_at=m.updated_at,
            record_count=record_count or 0,
            latest_record_date=latest_date,
            alert_count=alert_count or 0,
        )
        result.append(summary)
    return result


@router.post("", response_model=MemberResponse, status_code=201)
def create_member(data: MemberCreate, db: Session = Depends(get_db)):
    member = FamilyMember(**data.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.get("/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@router.put("/{member_id}", response_model=MemberResponse)
def update_member(member_id: int, data: MemberUpdate, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(member, field, value)
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{member_id}", status_code=204)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    db.delete(member)
    db.commit()
