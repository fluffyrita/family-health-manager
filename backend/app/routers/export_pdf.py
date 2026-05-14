import io
import urllib.parse
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

from app.database import get_db
from app.models.member import FamilyMember
from app.models.medical_visit import MedicalVisit
from app.models.medication import MedicationRecord
from app.routers.member_metric_groups import get_grouped_records

pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))

FONT = 'STSong-Light'

router = APIRouter(prefix="/api/members", tags=["export"])


def _style(name, size=10, bold=False, color=colors.black, leading=None, spaceBefore=0, spaceAfter=0):
    return ParagraphStyle(
        name, fontName=FONT, fontSize=size, leading=leading or size + 4,
        textColor=color, spaceBefore=spaceBefore, spaceAfter=spaceAfter,
    )


TITLE_STYLE = _style('Title', 16, spaceAfter=12)
H1_STYLE = _style('H1', 13, spaceBefore=12, spaceAfter=6)
H2_STYLE = _style('H2', 11, spaceBefore=8, spaceAfter=4)
NORMAL_STYLE = _style('Normal', 9)
SMALL_STYLE = _style('Small', 8, color=colors.grey)

TABLE_STYLE_BASE = TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), FONT),
    ('FONTSIZE', (0, 0), (-1, -1), 8),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.Color(0.8, 0.8, 0.8)),
    ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.93, 0.95, 0.98)),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('LEFTPADDING', (0, 0), (-1, -1), 4),
    ('RIGHTPADDING', (0, 0), (-1, -1), 4),
])


def _p(text, style=NORMAL_STYLE):
    return Paragraph(str(text) if text else '', style)


def _compute_age(birth_date):
    if not birth_date:
        return None
    today = date.today()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age if age >= 0 else None


@router.get("/{member_id}/export-pdf")
def export_member_pdf(member_id: int, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")

    visits = db.query(MedicalVisit).filter(
        MedicalVisit.member_id == member_id
    ).order_by(MedicalVisit.visit_date.desc()).all()

    medications = db.query(MedicationRecord).filter(
        MedicationRecord.member_id == member_id
    ).all()

    grouped_data = get_grouped_records(member_id, db)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
    )

    elements = []
    page_width = A4[0] - 36 * mm

    # Title
    elements.append(_p(f"{member.name} 的健康档案", TITLE_STYLE))
    elements.append(_p(f"导出日期：{date.today().isoformat()}", SMALL_STYLE))
    elements.append(Spacer(1, 8))

    # Section 1: Basic Info
    elements.append(_p("一、基本信息", H1_STYLE))
    age = _compute_age(member.birth_date)
    age_str = f"（{age}岁）" if age is not None else ""
    info_rows = [
        ["姓名", member.name, "性别", "男" if member.gender == "male" else "女"],
        ["出生日期", f"{member.birth_date or '未填写'}{age_str}", "身高体重",
         f"{member.height}cm / {member.weight}kg" if member.height and member.weight else "未填写"],
        ["过敏史", member.allergies or "暂无", "血型", member.blood_type or "未知"],
    ]
    t = Table(info_rows, colWidths=[page_width * 0.12, page_width * 0.38, page_width * 0.12, page_width * 0.38])
    t.setStyle(TABLE_STYLE_BASE)
    elements.append(t)

    for label, value in [
        ("既往病史", member.medical_history),
        ("健康摘要", getattr(member, 'health_summary', None)),
        ("生活习惯", getattr(member, 'lifestyle_habits', None)),
        ("家族病史", getattr(member, 'family_history', None)),
    ]:
        if value:
            elements.append(Spacer(1, 4))
            elements.append(_p(f"{label}：{value}", NORMAL_STYLE))

    # Section 2: Medical Visits
    elements.append(_p("二、既往就诊", H1_STYLE))
    if visits:
        visit_rows = [["时间", "科室", "主要检查结果", "处方/医嘱"]]
        for v in visits:
            visit_rows.append([
                str(v.visit_date) if v.visit_date else "",
                v.department or "",
                v.diagnosis or "",
                v.prescription or "",
            ])
        t = Table(visit_rows, colWidths=[page_width * 0.15, page_width * 0.13, page_width * 0.40, page_width * 0.32])
        t.setStyle(TABLE_STYLE_BASE)
        elements.append(t)
    else:
        elements.append(_p("暂无就诊记录", SMALL_STYLE))

    # Medications
    if medications:
        elements.append(_p("用药记录", H1_STYLE))
        med_rows = [["药品", "剂量", "频次", "用途", "状态"]]
        for m in medications:
            med_rows.append([
                m.name or "",
                m.dosage or "",
                m.frequency or "",
                m.purpose or "",
                "在用" if m.is_active else "已停",
            ])
        t = Table(med_rows, colWidths=[page_width * 0.25, page_width * 0.15, page_width * 0.20, page_width * 0.30, page_width * 0.10])
        t.setStyle(TABLE_STYLE_BASE)
        elements.append(t)

    # Section 3: Health Metrics
    if grouped_data:
        elements.append(_p("三、主要指标", H1_STYLE))
        for group in grouped_data:
            elements.append(_p(group["name"], H2_STYLE))
            if group.get("description"):
                elements.append(_p(group["description"], SMALL_STYLE))
            if not group.get("metrics"):
                elements.append(_p("暂无记录", SMALL_STYLE))
                continue

            dates = group.get("dates", [])
            header = ["指标", "参考范围"] + dates
            num_cols = len(header)
            col_w_indicator = page_width * 0.25
            col_w_ref = page_width * 0.15
            remaining = page_width - col_w_indicator - col_w_ref
            col_w_date = remaining / max(len(dates), 1)
            col_widths = [col_w_indicator, col_w_ref] + [col_w_date] * len(dates)

            rows = [header]
            abnormal_cells = []
            for metric in group["metrics"]:
                row = [
                    f"{metric['metric_name']}" + (f" ({metric['unit']})" if metric.get('unit') else ""),
                    metric.get("reference_range") or "-",
                ]
                for idx, val_obj in enumerate(metric.get("values", [])):
                    if val_obj is None:
                        row.append("-")
                    else:
                        v = val_obj.get("value", "")
                        if val_obj.get("is_abnormal"):
                            arrow = "↑" if val_obj.get("abnormal_direction") == "high" else "↓"
                            row.append(f"{v} {arrow}")
                            abnormal_cells.append((len(rows), 2 + idx))
                        else:
                            row.append(str(v))
                rows.append(row)

            t = Table(rows, colWidths=col_widths)
            style_cmds = list(TABLE_STYLE_BASE.getCommands())
            for r, c in abnormal_cells:
                style_cmds.append(('TEXTCOLOR', (c, r), (c, r), colors.red))
            t.setStyle(TableStyle(style_cmds))
            elements.append(t)
            elements.append(Spacer(1, 6))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()

    filename = f"{member.name}_健康档案_{date.today().isoformat()}.pdf"
    encoded_filename = urllib.parse.quote(filename)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        },
    )
