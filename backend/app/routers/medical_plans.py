from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.medical_plan import MedicalPlan
from app.models.member import FamilyMember

router = APIRouter(prefix="/api/medical-plans", tags=["medical-plans"])


class PlanCreate(BaseModel):
    member_id: int
    department: str
    content: str
    notes: Optional[str] = None


class PlanUpdate(BaseModel):
    department: Optional[str] = None
    content: Optional[str] = None
    is_done: Optional[bool] = None
    notes: Optional[str] = None


class PlanResponse(BaseModel):
    id: int
    member_id: int
    department: str
    content: str
    is_done: bool
    notes: Optional[str]
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


@router.get("", response_model=list[PlanResponse])
def list_plans(member_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(MedicalPlan)
    if member_id:
        query = query.filter(MedicalPlan.member_id == member_id)
    return query.order_by(MedicalPlan.created_at.desc()).all()


@router.post("", response_model=PlanResponse, status_code=201)
def create_plan(data: PlanCreate, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == data.member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="成员不存在")
    plan = MedicalPlan(**data.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.put("/{plan_id}", response_model=PlanResponse)
def update_plan(plan_id: int, data: PlanUpdate, db: Session = Depends(get_db)):
    plan = db.query(MedicalPlan).filter(MedicalPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="计划不存在")
    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(plan, key, val)
    db.commit()
    db.refresh(plan)
    return plan


@router.delete("/{plan_id}", status_code=204)
def delete_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(MedicalPlan).filter(MedicalPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="计划不存在")
    db.delete(plan)
    db.commit()
