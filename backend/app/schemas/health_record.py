from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class HealthRecordBase(BaseModel):
    member_id: int
    metric_id: int
    value_numeric: Optional[float] = None
    value_text: Optional[str] = None
    recorded_at: date
    source: str = "manual"
    notes: Optional[str] = None


class HealthRecordCreate(HealthRecordBase):
    pass


class HealthRecordBatchCreate(BaseModel):
    records: list[HealthRecordBase]


class HealthRecordResponse(HealthRecordBase):
    id: int
    is_abnormal: bool
    abnormal_direction: Optional[str] = None
    raw_report_id: Optional[int] = None
    created_at: datetime
    metric_name: Optional[str] = None
    metric_unit: Optional[str] = None
    category_name: Optional[str] = None

    model_config = {"from_attributes": True}


class TrendDataPoint(BaseModel):
    date: date
    value: Optional[float]
    is_abnormal: bool = False


class TrendResponse(BaseModel):
    metric_id: int
    metric_name: str
    unit: str
    reference_low: Optional[float]
    reference_high: Optional[float]
    data: list[TrendDataPoint]


class CategoryResponse(BaseModel):
    id: int
    name: str
    name_en: str
    description: Optional[str]
    display_order: int

    model_config = {"from_attributes": True}


class MetricResponse(BaseModel):
    id: int
    category_id: int
    name: str
    name_en: str
    unit: str
    reference_low: Optional[float]
    reference_high: Optional[float]
    reference_text: Optional[str]
    data_type: str

    model_config = {"from_attributes": True}
