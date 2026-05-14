from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.health_record import HealthRecord
from app.models.health_category import HealthCategory, MetricDefinition
from app.schemas.health_record import (
    HealthRecordCreate,
    HealthRecordBatchCreate,
    HealthRecordResponse,
    TrendResponse,
    TrendDataPoint,
    CategoryResponse,
    MetricResponse,
)

router = APIRouter(prefix="/api/health-records", tags=["health-records"])


def check_abnormal(value: Optional[float], metric: MetricDefinition, gender: str = None) -> tuple[bool, Optional[str]]:
    if value is None or metric.data_type != "numeric":
        return False, None
    low = metric.reference_low
    high = metric.reference_high
    if metric.gender_specific and gender:
        if gender == "male":
            low = metric.ref_low_male or low
            high = metric.ref_high_male or high
        elif gender == "female":
            low = metric.ref_low_female or low
            high = metric.ref_high_female or high
    # Handle reference_text patterns like "<50" — value above threshold is abnormal
    if low is None and high is None and metric.reference_text:
        import re
        m = re.match(r'<\s*([\d.]+)', metric.reference_text)
        if m and value > 0:
            threshold = float(m.group(1))
            if value > threshold:
                return True, "high"
            return False, None
    if low is not None and value < low:
        return True, "low"
    if high is not None and value > high:
        return True, "high"
    return False, None


@router.get("", response_model=list[HealthRecordResponse])
def list_records(
    member_id: Optional[int] = None,
    category_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(HealthRecord).join(MetricDefinition)
    if member_id:
        query = query.filter(HealthRecord.member_id == member_id)
    if category_id:
        query = query.filter(MetricDefinition.category_id == category_id)
    if start_date:
        query = query.filter(HealthRecord.recorded_at >= start_date)
    if end_date:
        query = query.filter(HealthRecord.recorded_at <= end_date)
    records = query.order_by(HealthRecord.recorded_at.desc()).limit(limit).all()
    result = []
    for r in records:
        metric = db.query(MetricDefinition).filter(MetricDefinition.id == r.metric_id).first()
        category = db.query(HealthCategory).filter(HealthCategory.id == metric.category_id).first() if metric else None
        result.append(HealthRecordResponse(
            id=r.id,
            member_id=r.member_id,
            metric_id=r.metric_id,
            value_numeric=r.value_numeric,
            value_text=r.value_text,
            recorded_at=r.recorded_at,
            source=r.source,
            notes=r.notes,
            is_abnormal=r.is_abnormal,
            abnormal_direction=r.abnormal_direction,
            raw_report_id=r.raw_report_id,
            created_at=r.created_at,
            metric_name=metric.name if metric else None,
            metric_unit=metric.unit if metric else None,
            category_name=category.name if category else None,
        ))
    return result


@router.post("", response_model=HealthRecordResponse, status_code=201)
def create_record(data: HealthRecordCreate, db: Session = Depends(get_db)):
    metric = db.query(MetricDefinition).filter(MetricDefinition.id == data.metric_id).first()
    if not metric:
        raise HTTPException(status_code=400, detail="Invalid metric_id")

    from app.models.member import FamilyMember
    member = db.query(FamilyMember).filter(FamilyMember.id == data.member_id).first()
    if not member:
        raise HTTPException(status_code=400, detail="Invalid member_id")

    is_abnormal, direction = check_abnormal(data.value_numeric, metric, member.gender)
    record = HealthRecord(
        **data.model_dump(),
        is_abnormal=is_abnormal,
        abnormal_direction=direction,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    category = db.query(HealthCategory).filter(HealthCategory.id == metric.category_id).first()
    return HealthRecordResponse(
        id=record.id,
        member_id=record.member_id,
        metric_id=record.metric_id,
        value_numeric=record.value_numeric,
        value_text=record.value_text,
        recorded_at=record.recorded_at,
        source=record.source,
        notes=record.notes,
        is_abnormal=record.is_abnormal,
        abnormal_direction=record.abnormal_direction,
        raw_report_id=record.raw_report_id,
        created_at=record.created_at,
        metric_name=metric.name,
        metric_unit=metric.unit,
        category_name=category.name if category else None,
    )


@router.post("/batch", response_model=list[HealthRecordResponse], status_code=201)
def create_records_batch(data: HealthRecordBatchCreate, db: Session = Depends(get_db)):
    results = []
    for record_data in data.records:
        metric = db.query(MetricDefinition).filter(MetricDefinition.id == record_data.metric_id).first()
        if not metric:
            continue
        from app.models.member import FamilyMember
        member = db.query(FamilyMember).filter(FamilyMember.id == record_data.member_id).first()
        if not member:
            continue
        is_abnormal, direction = check_abnormal(record_data.value_numeric, metric, member.gender)
        record = HealthRecord(
            **record_data.model_dump(),
            is_abnormal=is_abnormal,
            abnormal_direction=direction,
        )
        db.add(record)
        db.flush()
        category = db.query(HealthCategory).filter(HealthCategory.id == metric.category_id).first()
        results.append(HealthRecordResponse(
            id=record.id,
            member_id=record.member_id,
            metric_id=record.metric_id,
            value_numeric=record.value_numeric,
            value_text=record.value_text,
            recorded_at=record.recorded_at,
            source=record.source,
            notes=record.notes,
            is_abnormal=record.is_abnormal,
            abnormal_direction=record.abnormal_direction,
            raw_report_id=record.raw_report_id,
            created_at=record.created_at,
            metric_name=metric.name,
            metric_unit=metric.unit,
            category_name=category.name if category else None,
        ))
    db.commit()
    return results


@router.get("/trends", response_model=TrendResponse)
def get_trends(
    member_id: int,
    metric_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    metric = db.query(MetricDefinition).filter(MetricDefinition.id == metric_id).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")

    query = db.query(HealthRecord).filter(
        HealthRecord.member_id == member_id,
        HealthRecord.metric_id == metric_id,
    )
    if start_date:
        query = query.filter(HealthRecord.recorded_at >= start_date)
    if end_date:
        query = query.filter(HealthRecord.recorded_at <= end_date)
    records = query.order_by(HealthRecord.recorded_at).all()

    data_points = [
        TrendDataPoint(date=r.recorded_at, value=r.value_numeric, is_abnormal=r.is_abnormal)
        for r in records
    ]
    return TrendResponse(
        metric_id=metric.id,
        metric_name=metric.name,
        unit=metric.unit,
        reference_low=metric.reference_low,
        reference_high=metric.reference_high,
        data=data_points,
    )


@router.delete("/{record_id}", status_code=204)
def delete_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(HealthRecord).filter(HealthRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()


meta_router = APIRouter(prefix="/api/meta", tags=["metadata"])


@meta_router.get("/categories", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return db.query(HealthCategory).order_by(HealthCategory.display_order).all()


@meta_router.get("/categories/{category_id}/metrics", response_model=list[MetricResponse])
def list_metrics(category_id: int, db: Session = Depends(get_db)):
    return db.query(MetricDefinition).filter(MetricDefinition.category_id == category_id).all()


@meta_router.get("/metrics", response_model=list[MetricResponse])
def list_all_metrics(db: Session = Depends(get_db)):
    return db.query(MetricDefinition).all()
