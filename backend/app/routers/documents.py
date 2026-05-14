import uuid
import shutil
from datetime import date, datetime
from typing import Optional
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import UPLOAD_DIR
from app.database import get_db
from app.models.document import MedicalDocument
from app.models.member import FamilyMember

router = APIRouter(prefix="/api/documents", tags=["documents"])

DOCS_DIR = UPLOAD_DIR / "documents"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


class DocumentResponse(BaseModel):
    id: int
    member_id: int
    title: str
    doc_type: str
    file_name: str
    file_path: str
    report_date: Optional[date]
    hospital: Optional[str]
    notes: Optional[str]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    member_id: Optional[int] = None,
    doc_type: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(MedicalDocument)
    if member_id:
        query = query.filter(MedicalDocument.member_id == member_id)
    if doc_type:
        query = query.filter(MedicalDocument.doc_type == doc_type)
    return query.order_by(MedicalDocument.created_at.desc()).all()


@router.post("", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    member_id: int = Form(...),
    title: str = Form(...),
    doc_type: str = Form(default="体检报告"),
    report_date: Optional[str] = Form(default=None),
    hospital: Optional[str] = Form(default=None),
    notes: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="成员不存在")

    ext = Path(file.filename).suffix or ".pdf"
    report_date_val = None
    if report_date:
        try:
            report_date_val = date.fromisoformat(report_date)
        except (ValueError, TypeError):
            pass

    # Generate filename: 人名_日期_序号.ext
    date_str = report_date_val.isoformat() if report_date_val else date.today().isoformat()
    prefix = f"{member.name}_{date_str}_"
    existing_count = db.query(MedicalDocument).filter(
        MedicalDocument.file_name.like(f"{prefix}%")
    ).count()
    seq = existing_count + 1
    filename = f"{prefix}{seq:02d}{ext}"
    file_path = DOCS_DIR / filename

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    doc = MedicalDocument(
        member_id=member_id,
        title=title,
        doc_type=doc_type,
        file_path=str(file_path),
        file_name=filename,
        report_date=report_date_val,
        hospital=hospital,
        notes=notes,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    file_path = Path(doc.file_path)
    if file_path.exists():
        file_path.unlink()
    db.delete(doc)
    db.commit()


@router.get("/{doc_id}/view")
def view_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    file_path = Path(doc.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    from fastapi.responses import FileResponse
    return FileResponse(path=str(file_path))


@router.get("/{doc_id}/download")
def download_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    file_path = Path(doc.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    from fastapi.responses import FileResponse
    return FileResponse(path=str(file_path), filename=doc.file_name)
