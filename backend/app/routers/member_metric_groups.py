import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.member import FamilyMember
from app.models.member_metric_group import MemberMetricGroup
from app.models.health_record import HealthRecord
from app.models.health_category import MetricDefinition

router = APIRouter(prefix="/api/members", tags=["member-metric-groups"])

# Display order for categories within a group (matches typical report ordering)
_CATEGORY_ORDER = {
    8: 1,   # 血压心率
    1: 2,   # 血常规
    2: 3,   # 肝功能
    3: 4,   # 肾功能
    4: 5,   # 血脂
    5: 6,   # 血糖
    9: 7,   # 电解质
    6: 8,   # 甲状腺功能
    12: 9,  # 骨代谢
    10: 10, # 心肌酶谱
    7: 11,  # 尿常规
    11: 12, # 其他生化
}


@router.get("/{member_id}/metric-groups")
def get_metric_groups(member_id: int, db: Session = Depends(get_db)):
    groups = db.query(MemberMetricGroup).filter(
        MemberMetricGroup.member_id == member_id
    ).order_by(MemberMetricGroup.display_order).all()
    return [
        {
            "id": g.id,
            "name": g.name,
            "description": g.description,
            "category_ids": json.loads(g.category_ids) if g.category_ids else [],
            "display_order": g.display_order,
            "is_other": g.is_other,
            "section": g.section or "metrics",
        }
        for g in groups
    ]


def _format_num(v):
    if v is None:
        return ""
    if v == int(v):
        return str(int(v))
    return f"{v:g}"


def _get_reference_range(metric, gender: str) -> str | None:
    if metric.gender_specific and gender:
        if gender == "male" and metric.ref_low_male is not None and metric.ref_high_male is not None:
            return f"{_format_num(metric.ref_low_male)}~{_format_num(metric.ref_high_male)}"
        elif gender == "female" and metric.ref_low_female is not None and metric.ref_high_female is not None:
            return f"{_format_num(metric.ref_low_female)}~{_format_num(metric.ref_high_female)}"
    if metric.reference_text:
        return metric.reference_text
    if metric.reference_low is not None and metric.reference_high is not None:
        return f"{_format_num(metric.reference_low)}~{_format_num(metric.reference_high)}"
    return None


@router.get("/{member_id}/grouped-records")
def get_grouped_records(member_id: int, db: Session = Depends(get_db)):
    groups = db.query(MemberMetricGroup).filter(
        MemberMetricGroup.member_id == member_id
    ).order_by(MemberMetricGroup.display_order).all()

    if not groups:
        return []

    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    gender = member.gender if member else ""

    records = db.query(HealthRecord).filter(
        HealthRecord.member_id == member_id
    ).order_by(HealthRecord.recorded_at.desc()).all()

    metric_cache = {}
    def get_metric(metric_id):
        if metric_id not in metric_cache:
            metric_cache[metric_id] = db.query(MetricDefinition).filter(
                MetricDefinition.id == metric_id
            ).first()
        return metric_cache[metric_id]

    all_records_with_metric = [(r, get_metric(r.metric_id)) for r in records]

    assigned_record_ids = set()
    metrics_groups = []
    imaging_groups = []
    metrics_seq = 1
    imaging_seq = 1

    for group in groups:
        if group.is_other:
            continue
        cat_ids = json.loads(group.category_ids) if group.category_ids else []
        met_ids = json.loads(group.metric_ids) if group.metric_ids else []
        group_records = []
        for r, metric in all_records_with_metric:
            if not metric:
                continue
            if metric.category_id in cat_ids or metric.id in met_ids:
                group_records.append((r, metric))
                assigned_record_ids.add(r.id)

        section = group.section or "metrics"
        if section == "imaging":
            built = _build_group(f"{imaging_seq}. {group.name}", group.description, group_records, gender, is_other=False)
            built["section"] = "imaging"
            imaging_groups.append(built)
            imaging_seq += 1
        else:
            built = _build_group(f"{metrics_seq}. {group.name}", group.description, group_records, gender, is_other=False)
            built["section"] = "metrics"
            metrics_groups.append(built)
            metrics_seq += 1

    other_group = next((g for g in groups if g.is_other), None)
    if other_group:
        other_records = [(r, m) for r, m in all_records_with_metric if r.id not in assigned_record_ids]
        built = _build_group(f"{metrics_seq}. {other_group.name}", other_group.description, other_records, gender, is_other=True)
        built["section"] = "metrics"
        metrics_groups.append(built)

    return metrics_groups + imaging_groups


def _build_group(name: str, description: str, records: list, gender: str, is_other: bool = False) -> dict:
    if not records:
        return {"name": name, "description": description, "dates": [], "metrics": []}

    # Collect unique dates (most recent 5)
    dates_set = set()
    for r, _ in records:
        if r.recorded_at:
            dates_set.add(str(r.recorded_at))
    dates = sorted(dates_set, reverse=True)[:5]

    # Group records by metric_id
    metric_records = {}
    for r, metric in records:
        if not metric:
            continue
        if metric.id not in metric_records:
            metric_records[metric.id] = {"metric": metric, "records": []}
        metric_records[metric.id]["records"].append(r)

    # Build metric rows
    metrics_list = []
    for metric_id, data in metric_records.items():
        metric = data["metric"]
        date_value_map = {}
        for r in data["records"]:
            date_str = str(r.recorded_at) if r.recorded_at else None
            if date_str and date_str in dates and date_str not in date_value_map:
                value = r.value_numeric if r.value_numeric is not None else r.value_text
                use_sci = metric.reference_text and metric.reference_text.startswith('<')
                if isinstance(value, float) and use_sci and value > 0:
                    value = f"{value:.2E}"
                date_value_map[date_str] = {
                    "value": value,
                    "is_abnormal": r.is_abnormal,
                    "abnormal_direction": r.abnormal_direction,
                }

        values = [date_value_map.get(d) for d in dates]

        metrics_list.append({
            "metric_name": metric.name,
            "unit": metric.unit or "",
            "reference_range": _get_reference_range(metric, gender),
            "values": values,
            "_sort_key": (_CATEGORY_ORDER.get(metric.category_id, 99), getattr(metric, 'display_order', 0) or 0, metric.id) if is_other else (getattr(metric, 'display_order', 0) or 0, metric.id),
        })

    metrics_list.sort(key=lambda x: x.pop("_sort_key"))

    return {"name": name, "description": description, "dates": dates, "metrics": metrics_list}
