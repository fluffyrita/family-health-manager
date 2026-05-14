import base64
import io
import re
import uuid
import shutil
from datetime import date
from pathlib import Path
from typing import Optional

from PIL import Image

from fastapi import APIRouter, Depends, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import UPLOAD_DIR
from app.database import get_db
from app.models.member import FamilyMember
from app.models.health_record import HealthRecord
from app.models.health_category import MetricDefinition

router = APIRouter(prefix="/api/chat", tags=["chat"])


def parse_date_flexible(date_str: str) -> date:
    """Parse date from various formats the AI might output."""
    if not date_str:
        return date.today()
    date_str = date_str.strip()
    try:
        return date.fromisoformat(date_str)
    except (ValueError, TypeError):
        pass
    patterns = [
        (r'(\d{4})[.\-/年](\d{1,2})[.\-/月](\d{1,2})', lambda m: date(int(m.group(1)), int(m.group(2)), int(m.group(3)))),
        (r'(\d{4})[.\-/年](\d{1,2})', lambda m: date(int(m.group(1)), int(m.group(2)), 1)),
    ]
    for pattern, converter in patterns:
        m = re.search(pattern, date_str)
        if m:
            try:
                return converter(m)
            except (ValueError, TypeError):
                pass
    return date.today()


class ChatMessage(BaseModel):
    role: str
    content: str
    image: Optional[str] = None
    images: Optional[list[str]] = None
    has_images: Optional[bool] = False


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    image_base64: Optional[str] = None
    images: Optional[list[str]] = None
    image_filenames: Optional[list[str]] = None
    doc_filenames: Optional[list[str]] = None


class ChatResponse(BaseModel):
    reply: str
    actions_executed: list[dict] = []
    error: Optional[str] = None


def execute_action(action: dict, db: Session) -> dict:
    action_type = action.get("type")
    data = action.get("data", {})

    if action_type == "add_member":
        birth_date_val = parse_date_flexible(data.get("birth_date", "")) if data.get("birth_date") else None

        member = FamilyMember(
            name=data["name"],
            gender=data.get("gender", "male"),
            relationship=data.get("relationship", "其他"),
            birth_date=birth_date_val,
            blood_type=data.get("blood_type"),
            phone=data.get("phone"),
            medical_history=data.get("medical_history"),
        )
        db.add(member)
        db.commit()
        db.refresh(member)
        return {"success": True, "type": "add_member", "message": f"已添加成员: {member.name}"}

    elif action_type == "add_health_record":
        member_name = data.get("member_name")
        member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
        if not member:
            return {"success": False, "type": "add_health_record", "message": f"未找到成员: {member_name}"}

        records_data = data.get("records", [])
        saved_count = 0
        skipped = []
        all_metrics = db.query(MetricDefinition).all()
        # Common aliases for metric names the AI might use differently
        METRIC_ALIASES = {
            "天冬氨酸转氨酶": "谷草转氨酶",
            "天门冬氨酸氨基转移酶": "谷草转氨酶",
            "丙氨酸氨基转移酶": "谷丙转氨酶",
            "白/球比值": "白球比",
            "白球比值": "白球比",
            "A/G": "白球比",
            "r-谷氨酰转肽酶": "谷氨酰转肽酶",
            "γ-谷氨酰转肽酶": "谷氨酰转肽酶",
            "二氧化碳": "二氧化碳结合力",
            "CO2": "二氧化碳结合力",
            "载脂蛋白B1": "载脂蛋白B",
            "N-MID骨钙素": "N-端骨钙素",
            "骨钙素": "N-端骨钙素",
            "P1NP": "总I型前胶原氨基端延长肽",
            "PINP": "总I型前胶原氨基端延长肽",
            "甲状旁腺激素": "全段甲状旁腺激素",
            "PTH": "全段甲状旁腺激素",
            "维生素D": "25-羟基维生素D",
            "25羟基维生素D": "25-羟基维生素D",
            "25-OH-VD": "25-羟基维生素D",
            "AFP": "甲胎蛋白",
        }
        for rec in records_data:
            metric_name = rec.get("metric_name", "")
            metric_name = METRIC_ALIASES.get(metric_name, metric_name)
            metric = None
            for m in all_metrics:
                if m.name == metric_name or (m.name_en and m.name_en == metric_name):
                    metric = m
                    break
            if not metric:
                # Fuzzy match: require substring to be at least 3 chars
                # and cover at least 50% of the shorter string
                for m in all_metrics:
                    if metric_name in m.name and len(metric_name) >= 3 and len(metric_name) >= len(m.name) * 0.5:
                        metric = m
                        break
                    if m.name in metric_name and len(m.name) >= 3 and len(m.name) >= len(metric_name) * 0.5:
                        metric = m
                        break
            if not metric:
                # Auto-create unrecognized metric in "其他生化" category
                from app.models.health_category import HealthCategory
                other_cat = db.query(HealthCategory).filter(HealthCategory.name_en == "other_biochemistry").first()
                if not other_cat:
                    other_cat = db.query(HealthCategory).filter(HealthCategory.name == "其他生化").first()
                cat_id = other_cat.id if other_cat else 11
                ref_low = rec.get("reference_low")
                ref_high = rec.get("reference_high")
                new_metric = MetricDefinition(
                    category_id=cat_id,
                    name=metric_name,
                    name_en="",
                    unit=rec.get("unit", ""),
                    reference_low=float(ref_low) if ref_low is not None else None,
                    reference_high=float(ref_high) if ref_high is not None else None,
                    data_type="numeric",
                    gender_specific=False,
                )
                db.add(new_metric)
                db.flush()
                metric = new_metric
                all_metrics.append(metric)
            else:
                # Update reference range from report data (report values take priority)
                ref_low = rec.get("reference_low")
                ref_high = rec.get("reference_high")
                if ref_low is not None and ref_high is not None:
                    metric.reference_low = float(ref_low)
                    metric.reference_high = float(ref_high)
                if rec.get("unit") and not metric.unit:
                    metric.unit = rec["unit"]

            value = rec.get("value")
            try:
                value_numeric = float(value) if value is not None else None
            except (ValueError, TypeError):
                value_numeric = None

            from app.routers.health_records import check_abnormal
            is_abnormal, direction = check_abnormal(value_numeric, metric, member.gender)

            recorded_date = parse_date_flexible(rec.get("recorded_at", ""))

            record = HealthRecord(
                member_id=member.id,
                metric_id=metric.id,
                value_numeric=value_numeric,
                value_text=str(value) if value_numeric is None and value else None,
                is_abnormal=is_abnormal,
                abnormal_direction=direction,
                recorded_at=recorded_date,
                source="chat",
            )
            db.add(record)
            saved_count += 1

        db.commit()
        msg = f"已为 {member_name} 录入 {saved_count} 条记录"
        if skipped:
            msg += f"（{len(skipped)} 项未匹配: {', '.join(skipped[:5])}）"
        return {"success": True, "type": "add_health_record", "message": msg}

    elif action_type == "query_members":
        members = db.query(FamilyMember).all()
        member_list = [{"name": m.name, "gender": m.gender, "relationship": m.relationship} for m in members]
        return {"success": True, "type": "query_members", "data": member_list, "message": f"共 {len(member_list)} 位成员"}

    elif action_type == "query_records":
        member_name = data.get("member_name")
        member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
        if not member:
            return {"success": False, "type": "query_records", "message": f"未找到成员: {member_name}"}
        records = db.query(HealthRecord).filter(
            HealthRecord.member_id == member.id
        ).order_by(HealthRecord.recorded_at.desc()).limit(20).all()
        records_list = []
        for r in records:
            metric = db.query(MetricDefinition).filter(MetricDefinition.id == r.metric_id).first()
            records_list.append({
                "metric": metric.name if metric else "未知",
                "value": r.value_numeric or r.value_text,
                "date": str(r.recorded_at),
                "abnormal": r.is_abnormal,
            })
        return {"success": True, "type": "query_records", "data": records_list, "message": f"{member_name} 最近 {len(records_list)} 条记录"}

    elif action_type == "add_medication":
        from app.models.medication import MedicationRecord
        member_name = data.get("member_name")
        member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
        if not member:
            return {"success": False, "type": "add_medication", "message": f"未找到成员: {member_name}"}

        start_date_val = parse_date_flexible(data.get("start_date", "")) if data.get("start_date") else None
        end_date_val = parse_date_flexible(data.get("end_date", "")) if data.get("end_date") else None

        med = MedicationRecord(
            member_id=member.id,
            name=data.get("name", ""),
            dosage=data.get("dosage"),
            frequency=data.get("frequency"),
            start_date=start_date_val,
            end_date=end_date_val,
            is_active=data.get("is_active", True),
            purpose=data.get("purpose"),
            notes=data.get("notes"),
        )
        db.add(med)
        db.commit()
        return {"success": True, "type": "add_medication", "message": f"已为 {member_name} 添加用药记录: {med.name}"}

    elif action_type == "add_medical_visit":
        from app.models.medical_visit import MedicalVisit
        member_name = data.get("member_name")
        member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
        if not member:
            return {"success": False, "type": "add_medical_visit", "message": f"未找到成员: {member_name}"}

        visit_date_val = parse_date_flexible(data.get("visit_date", ""))

        visit = MedicalVisit(
            member_id=member.id,
            visit_date=visit_date_val,
            hospital=data.get("hospital"),
            department=data.get("department"),
            doctor=data.get("doctor"),
            diagnosis=data.get("diagnosis"),
            prescription=data.get("prescription"),
            cost=data.get("cost"),
            notes=data.get("notes"),
        )
        db.add(visit)
        db.commit()
        return {"success": True, "type": "add_medical_visit", "message": f"已为 {member_name} 添加就医记录: {data.get('hospital', '')} {data.get('department', '')}"}

    elif action_type == "update_member_info":
        member_name = data.get("member_name")
        member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
        if not member:
            return {"success": False, "type": "update_member_info", "message": f"未找到成员: {member_name}"}

        updated_fields = []
        if data.get("height") is not None:
            member.height = data["height"]
            updated_fields.append("身高")
        if data.get("weight") is not None:
            member.weight = data["weight"]
            updated_fields.append("体重")
        if data.get("allergies") is not None:
            member.allergies = data["allergies"]
            updated_fields.append("过敏史")
        if data.get("health_summary") is not None:
            member.health_summary = data["health_summary"]
            updated_fields.append("健康摘要")
        if data.get("lifestyle_habits") is not None:
            member.lifestyle_habits = data["lifestyle_habits"]
            updated_fields.append("生活习惯")
        if data.get("family_history") is not None:
            member.family_history = data["family_history"]
            updated_fields.append("家族病史")
        if data.get("birth_date"):
            parsed = parse_date_flexible(data["birth_date"])
            if parsed != date.today():
                member.birth_date = parsed
                updated_fields.append("出生日期")

        db.commit()
        return {"success": True, "type": "update_member_info", "message": f"已更新 {member_name} 的: {', '.join(updated_fields)}"}

    elif action_type == "add_imaging_report":
        member_name = data.get("member_name")
        member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
        if not member:
            return {"success": False, "type": "add_imaging_report", "message": f"未找到成员: {member_name}"}

        from app.models.imaging_report import ImagingReport
        import json as _json

        exam_date_val = parse_date_flexible(data.get("exam_date", ""))
        findings_data = data.get("findings", [])

        # Validate findings structure: must be per-organ, not a single "检查所见" blob
        if findings_data and len(findings_data) == 1 and findings_data[0].get("organ", "") in ("检查所见", "检查结果", "所见"):
            return {"success": False, "type": "add_imaging_report",
                    "message": "findings必须按器官拆分（如肝脏、胆囊、脾脏等），不能合并为一个'检查所见'条目。请重新按器官拆分后录入。"}

        # Validate each finding has a specific organ name and non-empty description
        for f in findings_data:
            organ = f.get("organ", "").strip()
            desc = f.get("description", "").strip()
            if not organ or organ in ("检查所见", "检查结果", "所见"):
                return {"success": False, "type": "add_imaging_report",
                        "message": f"findings中的organ必须是具体器官名（如肝脏、胆囊），不能是'{organ}'。请重新录入。"}

        findings_json = _json.dumps(findings_data, ensure_ascii=False) if findings_data else "[]"

        report = ImagingReport(
            member_id=member.id,
            exam_type=data.get("exam_type", "影像检查"),
            exam_date=exam_date_val,
            hospital=data.get("hospital"),
            findings=findings_json,
            conclusion=data.get("conclusion"),
        )
        db.add(report)
        db.commit()
        return {"success": True, "type": "add_imaging_report", "message": f"已为 {member_name} 添加影像检查: {data.get('exam_type', '')}"}

    return {"success": False, "type": action_type, "message": "未知指令类型"}


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        from app.services.chat_service import chat_with_llm, parse_actions
        messages = [m.model_dump() for m in request.messages]
        reply = await chat_with_llm(messages, images=request.images)

        clean_reply, actions = parse_actions(reply)

        # Detect hallucinated action: AI says it recorded but no action block found
        if not actions and _looks_like_recording(reply):
            # Retry with a correction message
            retry_messages = messages + [
                {"role": "assistant", "content": reply},
                {"role": "user", "content": "你的回复中没有包含action代码块，数据没有被录入。请重新输出完整的```action```代码块来录入数据。直接输出action块即可，不需要重复解读。"},
            ]
            retry_reply = await chat_with_llm(retry_messages, images=None)
            _, retry_actions = parse_actions(retry_reply)
            if retry_actions:
                actions = retry_actions
                clean_reply = clean_reply + "\n\n（数据已补充录入）"

        actions_executed = []
        for action in actions:
            result = execute_action(action, db)
            actions_executed.append(result)

        # Auto-save uploaded files to documents system
        if (request.image_filenames or request.doc_filenames) and actions_executed:
            member_id = _extract_member_id(actions_executed, db)
            if member_id:
                _auto_save_documents(member_id, request.image_filenames or [], request.doc_filenames or [], db, actions_executed)

        return ChatResponse(reply=clean_reply, actions_executed=actions_executed)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return ChatResponse(reply="", error=f"对话服务异常: {str(e)}")


def _looks_like_recording(reply: str) -> bool:
    """Detect if the AI claims it recorded data without actually outputting action blocks."""
    indicators = ["已为", "录入", "已录入", "已添加", "条记录"]
    count = sum(1 for ind in indicators if ind in reply)
    return count >= 2


def _extract_member_id(actions_executed: list[dict], db: Session) -> Optional[int]:
    """Extract member_id from successfully executed actions."""
    for result in actions_executed:
        if not result.get("success"):
            continue
        msg = result.get("message", "")
        match = re.search(r"已(?:为|添加成员[：:]\s*)\s*(.+?)\s*(?:录入|添加|更新|的)", msg)
        if match:
            member_name = match.group(1)
            member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
            if member:
                return member.id
        match2 = re.search(r"已添加成员[：:]\s*(.+)", msg)
        if match2:
            member_name = match2.group(1).strip()
            member = db.query(FamilyMember).filter(FamilyMember.name == member_name).first()
            if member:
                return member.id
    return None


def _auto_save_documents(member_id: int, image_filenames: list[str], doc_filenames: list[str], db: Session, actions_executed: list[dict] = None):
    """Create MedicalDocument records for chat-uploaded files with proper naming."""
    from app.models.document import MedicalDocument
    from app.models.member import FamilyMember

    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    member_name = member.name if member else "未知"

    # Determine doc_type from executed actions
    has_imaging = False
    report_date_str = None
    if actions_executed:
        for result in actions_executed:
            if result.get("success") and result.get("type") == "add_imaging_report":
                has_imaging = True
                break
        # Try to extract report date from actions
        for result in actions_executed:
            if result.get("success"):
                msg = result.get("message", "")
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})', msg)
                if date_match:
                    report_date_str = date_match.group(1)
                    break

    all_filenames = image_filenames + doc_filenames
    for filename in all_filenames:
        file_path = UPLOAD_DIR / filename
        if not file_path.exists():
            continue
        existing = db.query(MedicalDocument).filter(
            MedicalDocument.file_name == filename
        ).first()
        if existing:
            continue

        ext = Path(filename).suffix.lower()
        if has_imaging:
            doc_type = "影像报告"
            type_label = "影像报告"
        elif ext in (".jpg", ".jpeg", ".png", ".bmp"):
            doc_type = "检验报告"
            type_label = "检验报告"
        elif ext == ".pdf":
            doc_type = "体检报告"
            type_label = "体检报告"
        else:
            doc_type = "其他"
            type_label = "报告"

        # Rename file to 人名_日期_序号 format
        file_date_str = report_date_str or date.today().isoformat()
        prefix = f"{member_name}_{file_date_str}_"
        existing_count = db.query(MedicalDocument).filter(
            MedicalDocument.file_name.like(f"{prefix}%")
        ).count()
        seq = existing_count + 1
        new_name = f"{prefix}{seq:02d}{ext}"
        new_path = UPLOAD_DIR / new_name

        if file_path != new_path:
            file_path.rename(new_path)

        try:
            report_date_val = date.fromisoformat(file_date_str)
        except (ValueError, TypeError):
            report_date_val = date.today()

        doc = MedicalDocument(
            member_id=member_id,
            title=f"{member_name}{file_date_str} {type_label}",
            doc_type=doc_type,
            file_path=str(new_path),
            file_name=new_name,
            report_date=report_date_val,
            notes="聊天上传报告",
        )
        db.add(doc)
    db.commit()


@router.post("/upload-image")
async def upload_chat_image(file: UploadFile = File(...)):
    ext = Path(file.filename).suffix or ".png"
    filename = f"chat_{uuid.uuid4().hex}{ext}"
    file_path = UPLOAD_DIR / filename

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    img = Image.open(file_path)
    max_size = 1920
    if img.width > max_size or img.height > max_size:
        ratio = min(max_size / img.width, max_size / img.height)
        new_w = int(img.width * ratio)
        new_h = int(img.height * ratio)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        if img.mode == "RGBA":
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        image_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    else:
        with open(file_path, "rb") as f:
            image_base64 = base64.b64encode(f.read()).decode("utf-8")

    return {"filename": filename, "image_base64": image_base64}


@router.post("/upload-document")
async def upload_chat_document(file: UploadFile = File(...)):
    ext = Path(file.filename).suffix.lower()
    if ext not in (".pdf", ".docx", ".doc"):
        return {"error": "仅支持 PDF 和 Word 文档"}

    filename = f"doc_{uuid.uuid4().hex}{ext}"
    file_path = UPLOAD_DIR / filename

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    text = ""
    try:
        if ext == ".pdf":
            import fitz
            doc = fitz.open(str(file_path))
            for page in doc:
                text += page.get_text()
            doc.close()
        elif ext in (".docx", ".doc"):
            from docx import Document
            doc = Document(str(file_path))
            for para in doc.paragraphs:
                text += para.text + "\n"
            for table in doc.tables:
                for row in table.rows:
                    text += " | ".join(cell.text for cell in row.cells) + "\n"
    except Exception as e:
        return {"error": f"文档解析失败: {str(e)}"}

    max_chars = 8000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n...(文档内容过长，已截断)"

    return {"filename": file.filename, "stored_filename": filename, "text": text.strip()}
