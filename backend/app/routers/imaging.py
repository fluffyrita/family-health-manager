import json
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.imaging_report import ImagingReport

router = APIRouter(prefix="/api/members", tags=["imaging-reports"])


class FindingItem(BaseModel):
    organ: str
    description: str


class ImagingReportCreate(BaseModel):
    exam_type: str
    exam_date: str
    hospital: Optional[str] = None
    findings: list[FindingItem]
    conclusion: Optional[str] = None


class ImagingReportUpdate(BaseModel):
    exam_type: Optional[str] = None
    exam_date: Optional[str] = None
    hospital: Optional[str] = None
    findings: Optional[list[FindingItem]] = None
    conclusion: Optional[str] = None


class ImagingReportResponse(BaseModel):
    id: int
    member_id: int
    exam_type: str
    exam_date: date
    hospital: Optional[str]
    findings: list[FindingItem]
    conclusion: Optional[str]

    class Config:
        from_attributes = True


@router.get("/{member_id}/imaging-reports", response_model=list[ImagingReportResponse])
def list_imaging_reports(member_id: int, db: Session = Depends(get_db)):
    reports = db.query(ImagingReport).filter(
        ImagingReport.member_id == member_id
    ).order_by(ImagingReport.exam_date.desc()).all()

    result = []
    for r in reports:
        findings = json.loads(r.findings) if r.findings else []
        result.append(ImagingReportResponse(
            id=r.id,
            member_id=r.member_id,
            exam_type=r.exam_type,
            exam_date=r.exam_date,
            hospital=r.hospital,
            findings=findings,
            conclusion=r.conclusion,
        ))
    return result


@router.post("/{member_id}/imaging-reports", response_model=ImagingReportResponse, status_code=201)
def create_imaging_report(member_id: int, data: ImagingReportCreate, db: Session = Depends(get_db)):
    findings_json = json.dumps([f.model_dump() for f in data.findings], ensure_ascii=False)
    try:
        exam_date_val = date.fromisoformat(data.exam_date)
    except (ValueError, TypeError):
        exam_date_val = date.today()

    report = ImagingReport(
        member_id=member_id,
        exam_type=data.exam_type,
        exam_date=exam_date_val,
        hospital=data.hospital,
        findings=findings_json,
        conclusion=data.conclusion,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    findings = json.loads(report.findings) if report.findings else []
    return ImagingReportResponse(
        id=report.id,
        member_id=report.member_id,
        exam_type=report.exam_type,
        exam_date=report.exam_date,
        hospital=report.hospital,
        findings=findings,
        conclusion=report.conclusion,
    )


@router.put("/imaging-reports/{report_id}", response_model=ImagingReportResponse)
def update_imaging_report(report_id: int, data: ImagingReportUpdate, db: Session = Depends(get_db)):
    report = db.query(ImagingReport).filter(ImagingReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    if data.exam_type is not None:
        report.exam_type = data.exam_type
    if data.exam_date is not None:
        try:
            report.exam_date = date.fromisoformat(data.exam_date)
        except (ValueError, TypeError):
            pass
    if data.hospital is not None:
        report.hospital = data.hospital
    if data.findings is not None:
        report.findings = json.dumps([f.model_dump() for f in data.findings], ensure_ascii=False)
    if data.conclusion is not None:
        report.conclusion = data.conclusion

    db.commit()
    db.refresh(report)

    findings = json.loads(report.findings) if report.findings else []
    return ImagingReportResponse(
        id=report.id,
        member_id=report.member_id,
        exam_type=report.exam_type,
        exam_date=report.exam_date,
        hospital=report.hospital,
        findings=findings,
        conclusion=report.conclusion,
    )


@router.delete("/imaging-reports/{report_id}", status_code=204)
def delete_imaging_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(ImagingReport).filter(ImagingReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    db.delete(report)
    db.commit()
