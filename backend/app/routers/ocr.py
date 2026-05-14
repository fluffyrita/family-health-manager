import json
import uuid
import shutil
from datetime import date
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.config import UPLOAD_DIR
from app.database import get_db
from app.models.report import RawReport
from app.models.health_record import HealthRecord
from app.models.health_category import MetricDefinition
from app.models.member import FamilyMember

router = APIRouter(prefix="/api/ocr", tags=["ocr"])


class ParsedMetricItem(BaseModel):
    metric_name: str
    metric_name_en: Optional[str] = None
    value: Optional[str] = None
    value_numeric: Optional[float] = None
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    is_abnormal: Optional[bool] = None


class OCRUploadResponse(BaseModel):
    report_id: int
    extracted_text: str
    report_type: Optional[str]
    parsed_metrics: list[ParsedMetricItem]
    confidence_score: Optional[float]


class ConfirmRequest(BaseModel):
    member_id: int
    recorded_at: date
    metrics: list[dict]


@router.post("/upload", response_model=OCRUploadResponse)
async def upload_and_ocr(
    member_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="Invalid member_id")

    ext = Path(file.filename).suffix or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = UPLOAD_DIR / filename
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        from app.services.ocr_service import ocr_service
        ocr_result = ocr_service.extract_text(str(file_path))
    except Exception as e:
        ocr_result = {"text": f"[OCR unavailable: {e}]", "confidence": 0}

    extracted_text = ocr_result.get("text", "")
    confidence = ocr_result.get("confidence", 0)

    try:
        from app.services.parser_service import parser_service
        parse_result = parser_service.parse(extracted_text)
    except Exception:
        parse_result = {"report_type": None, "metrics": []}

    report = RawReport(
        member_id=member_id,
        image_path=str(file_path),
        extracted_text=extracted_text,
        parsed_data=json.dumps(parse_result.get("metrics", []), ensure_ascii=False),
        report_type=parse_result.get("report_type"),
        processing_status="parsed" if parse_result.get("metrics") else "pending",
        confidence_score=confidence,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    parsed_metrics = [ParsedMetricItem(**m) for m in parse_result.get("metrics", [])]

    return OCRUploadResponse(
        report_id=report.id,
        extracted_text=extracted_text,
        report_type=parse_result.get("report_type"),
        parsed_metrics=parsed_metrics,
        confidence_score=confidence,
    )


@router.put("/reports/{report_id}/confirm")
def confirm_report(report_id: int, data: ConfirmRequest, db: Session = Depends(get_db)):
    report = db.query(RawReport).filter(RawReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    member = db.query(FamilyMember).filter(FamilyMember.id == data.member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="Invalid member_id")

    created_records = []
    for m in data.metrics:
        metric_id = m.get("metric_id")
        if not metric_id:
            metric = db.query(MetricDefinition).filter(
                MetricDefinition.name == m.get("metric_name")
            ).first()
            if not metric:
                continue
            metric_id = metric.id
        else:
            metric = db.query(MetricDefinition).filter(MetricDefinition.id == metric_id).first()
            if not metric:
                continue

        value_numeric = m.get("value_numeric")
        from app.routers.health_records import check_abnormal
        is_abnormal, direction = check_abnormal(value_numeric, metric, member.gender)

        record = HealthRecord(
            member_id=data.member_id,
            metric_id=metric_id,
            value_numeric=value_numeric,
            value_text=m.get("value_text"),
            is_abnormal=is_abnormal,
            abnormal_direction=direction,
            recorded_at=data.recorded_at,
            source="ocr",
            raw_report_id=report.id,
        )
        db.add(record)
        created_records.append(record)

    report.processing_status = "confirmed"
    report.report_date = data.recorded_at
    db.commit()

    return {"message": f"Saved {len(created_records)} records", "count": len(created_records)}


@router.get("/reports")
def list_reports(member_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(RawReport)
    if member_id:
        query = query.filter(RawReport.member_id == member_id)
    reports = query.order_by(RawReport.uploaded_at.desc()).all()
    return [
        {
            "id": r.id,
            "member_id": r.member_id,
            "report_type": r.report_type,
            "report_date": r.report_date,
            "hospital": r.hospital,
            "processing_status": r.processing_status,
            "uploaded_at": r.uploaded_at,
        }
        for r in reports
    ]
