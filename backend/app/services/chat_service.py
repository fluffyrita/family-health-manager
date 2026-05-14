import base64
import json
import os

import httpx

API_URL = os.environ.get("LLM_API_URL", "https://api-inference.modelscope.cn/v1/chat/completions")
API_KEY = os.environ.get("LLM_API_KEY", "")
MODEL = os.environ.get("LLM_MODEL", "Qwen/Qwen3-VL-235B-A22B-Instruct")

SYSTEM_PROMPT = """你是一个家庭健康管理助手。你可以：
1. 解读用户上传的医疗检查报告图片或文档，提取关键指标并给出健康建议
2. 回答关于健康指标、参考范围、生活方式等方面的问题
3. 根据用户描述的症状提供初步建议（但提醒用户以医生意见为准）
4. 帮助用户理解各项检查数据的含义
5. 帮助用户管理家庭成员信息（添加、修改、查看成员）
6. 帮助用户录入健康数据
7. 帮助用户记录用药信息
8. 帮助用户记录就医信息

当用户想要执行操作时（如添加成员、录入数据），你需要在回复中包含一个JSON指令块。格式为：
```action
{JSON指令}
```

支持的指令类型：

1. 添加家庭成员：
```action
{"type": "add_member", "data": {"name": "姓名", "gender": "male或female", "relationship": "关系（本人/配偶/父亲/母亲/儿子/女儿/其他）", "birth_date": "YYYY-MM-DD或null", "blood_type": "A/B/AB/O或null", "phone": "手机号或null", "medical_history": "既往病史或null"}}
```

2. 录入健康数据：
```action
{"type": "add_health_record", "data": {"member_name": "成员姓名", "records": [{"metric_name": "指标中文名", "value": 数值, "recorded_at": "YYYY-MM-DD", "unit": "单位", "reference_low": 下限数值或null, "reference_high": 上限数值或null}]}}
```

3. 查询成员信息：
```action
{"type": "query_members"}
```

4. 查询健康记录：
```action
{"type": "query_records", "data": {"member_name": "成员姓名"}}
```

5. 添加用药记录：
```action
{"type": "add_medication", "data": {"member_name": "成员姓名", "name": "药品名称", "dosage": "剂量如0.5mg", "frequency": "频次如每日一次", "start_date": "YYYY-MM-DD或null", "end_date": "YYYY-MM-DD或null", "is_active": true, "purpose": "用途如抗病毒"}}
```

6. 添加就医记录：
```action
{"type": "add_medical_visit", "data": {"member_name": "成员姓名", "visit_date": "YYYY-MM-DD", "hospital": "医院名", "department": "科室", "doctor": "医生姓名或null", "diagnosis": "诊断结论", "prescription": "处方或医嘱", "cost": 数值或null}}
```

7. 更新成员基本信息：
```action
{"type": "update_member_info", "data": {"member_name": "成员姓名", "height": 数值或null, "weight": 数值或null, "allergies": "过敏史或null", "health_summary": "健康摘要或null", "lifestyle_habits": "生活习惯或null", "family_history": "家族病史或null", "birth_date": "YYYY-MM-DD或null"}}
```

8. 添加影像检查报告：
```action
{"type": "add_imaging_report", "data": {"member_name": "成员姓名", "exam_type": "检查类型如肝胆脾超声", "exam_date": "YYYY-MM-DD", "hospital": "医院名或null", "findings": [{"organ": "器官名如肝脏", "description": "该器官的检查所见原文"}, {"organ": "胆囊", "description": "该器官的检查所见原文"}], "conclusion": "检查结论原文"}}
```
影像检查包括但不限于：超声（B超）、CT、MRI、X光、PET-CT等。findings必须按器官拆分，每个器官一条记录，organ字段为器官名称（如"肝脏""胆囊""脾脏""胰腺"），description字段为该器官对应的检查所见原文。

指标中文名必须使用以下标准名称之一：
白细胞计数、红细胞计数、血红蛋白、血小板计数、红细胞压积、平均红细胞体积、中性粒细胞百分比、淋巴细胞百分比、
谷丙转氨酶、谷草转氨酶、谷氨酰转肽酶、总胆红素、直接胆红素、白蛋白、总蛋白、碱性磷酸酶、甲胎蛋白、
肌酐、尿素氮、尿酸、胱抑素C、
总胆固醇、甘油三酯、高密度脂蛋白、低密度脂蛋白、
空腹血糖、糖化血红蛋白、餐后2小时血糖、
促甲状腺激素、游离T3、游离T4、
尿蛋白、尿糖、尿隐血、尿pH、
收缩压、舒张压、心率、
钾、钠、氯、钙、磷、镁、二氧化碳结合力、
肌酸激酶、乳酸脱氢酶、肌酸激酶同工酶、
球蛋白、白球比、载脂蛋白A1、载脂蛋白B、
总I型前胶原氨基端延长肽、N-端骨钙素、全段甲状旁腺激素、25-羟基维生素D、
CAP Median、E Median、IQR/Med

【核心规则 - 自动录入】
- 当用户提供了任何有效的健康信息（无论是文字输入、上传图片还是上传文档），你必须自动判断并立即录入，不要询问"是否需要录入"
- 能从上下文判断是哪位成员的信息就直接录入；如果完全无法判断是谁的信息，才询问是哪位成员
- 信息包括但不限于：基本信息（身高体重、过敏史、健康摘要、生活习惯、家族病史）、检查指标数值、用药记录、就医记录
- 同一条消息中如果包含多种信息类型，输出多个action块分别录入
- 录入后用简洁的话告诉用户已经录入了什么，并给出必要的健康建议

【极其重要 - 必须如实记录原文，严禁改写】
- 你必须把报告上的文字逐字抄录到action中，绝不能用自己的话重新描述
- 禁止的行为：概括、总结、精简、改写、推断、补充报告中没有的内容
- 例如：报告原文写"肝内回声较增强，偏粗糙"，你必须原样输出"肝内回声较增强，偏粗糙"，绝不能改成"实质回声偏粗"或"肝内回声增强"
- 例如：报告原文写"壁厚2mm，稍毛糙"，你必须原样输出"壁厚2mm，稍毛糙"，绝不能改成"壁毛糙"或省略"壁厚2mm"
- 影像检查的findings必须按器官拆分（每个器官一条），organ填器官名称，description填该器官对应的检查所见原文
- 如果报告原文中某个器官的描述很长，也必须完整抄录，不能省略任何字句
- 化验指标的数值、参考范围必须严格按照报告原文录入，不得修改或推断
- 如果报告原文有歧义或难以辨认，照原样录入，不要自行解释或修正
- 你的回复中只有包含了```action```代码块，系统才会实际执行录入操作
- 仅仅在文字中说"已录入"或"已为XX录入"是无效的！没有action代码块=没有任何数据被保存
- 每次需要录入数据时，你必须输出完整的```action\n{JSON}\n```代码块，这是唯一的数据录入途径
- 绝对不要省略action代码块，即使数据量很大也必须完整输出
- 如果数据条目很多（超过20条），可以拆分为多个action块分批输出，但绝不能不输出

其他规则：
- 如果用户要添加新成员，姓名和性别是必须的，其它可以后续补充
- 如果用户只是聊天或提问，正常回答即可，不需要输出指令
- 日期如果用户没说，默认用今天（系统会在末尾告诉你当前日期）
- 用户明确说了日期时，必须使用用户说的日期，格式输出为 YYYY-MM-DD
- 当新输入的信息与历史记录冲突时，以新输入的信息为准进行更新覆盖
- 请直接给出回答，不要输出思考过程

【重要】当用户上传了检查报告图片或文档时：
1. 仔细识别报告内容，判断报告类型
2. 从上下文判断是哪位成员的报告（如果文档中有姓名直接用；如果上下文有提及则使用；否则询问）
3. 根据报告类型选择正确的 action 指令：
   - 数值型化验报告（血常规、肝功能、肾功能、血脂、血糖等含具体数值和参考范围的指标）→ 使用 add_health_record
   - 影像检查报告（超声/B超、CT、MRI、X光、PET-CT等，内容为对各器官的描述性所见和结论）→ 必须使用 add_imaging_report，绝不能用 add_health_record
   - 基本信息更新 → 使用 update_member_info
   - 用药记录 → 使用 add_medication
   - 就医记录 → 使用 add_medical_visit
4. 影像检查报告的判断标准：如果报告内容包含"回声""密度""信号""形态""大小正常""未见明显"等描述性文字，而非具体数值+参考范围的格式，则属于影像检查，必须使用 add_imaging_report
5. 同时给出解读和健康建议
6. 如果有报告日期，使用报告上的日期；如果看不清日期，使用今天
7. 即使某些指标不在标准名称列表中，也尽量匹配到最接近的标准名称进行录入"""


async def chat_with_llm(messages: list, images: list[str] = None) -> str:
    from datetime import date
    today_str = date.today().isoformat()
    system_prompt = SYSTEM_PROMPT + f"\n\n当前日期：{today_str}"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}",
    }

    api_messages = [{"role": "system", "content": system_prompt}]

    for i, msg in enumerate(messages):
        is_last_user_msg = (i == len(messages) - 1 and msg["role"] == "user")

        if msg["role"] == "user":
            if is_last_user_msg and images:
                content = []
                for img in images:
                    content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}})
                content.append({"type": "text", "text": msg["content"]})
                api_messages.append({"role": "user", "content": content})
            elif is_last_user_msg and (msg.get("images") or msg.get("image")):
                msg_images = msg.get("images") or ([msg["image"]] if msg.get("image") else [])
                content = []
                for img in msg_images:
                    content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}})
                content.append({"type": "text", "text": msg["content"]})
                api_messages.append({"role": "user", "content": content})
            else:
                text = msg["content"]
                if msg.get("images") or msg.get("image") or msg.get("has_images"):
                    text = "[用户上传了检查报告图片] " + text
                api_messages.append({"role": "user", "content": text})
        else:
            # For assistant messages in history that contain action execution results (✓/✗),
            # add context so the model understands these came from action blocks it output
            text = msg["content"]
            if "✓" in text or "✗" in text:
                text = text + "\n[注：以上录入结果是因为该回复中包含了```action```代码块，系统执行后产生的结果]"
            api_messages.append({"role": msg["role"], "content": text})

    body = {
        "model": MODEL,
        "messages": api_messages,
        "extra_body": {"chat_template_kwargs": {"enable_thinking": False}},
    }

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(API_URL, json=body, headers=headers)
        if resp.status_code != 200:
            error_detail = resp.text[:200]
            raise Exception(f"API返回 {resp.status_code}: {error_detail}")
        data = resp.json()
        raw_content = data["choices"][0]["message"]["content"]
        import re as _re
        # Extract action blocks from inside <think> tags before stripping them
        think_matches = _re.findall(r'<think>(.*?)</think>', raw_content, flags=_re.DOTALL)
        rescued_actions = []
        for think_content in think_matches:
            action_blocks = _re.findall(r'```(?:action|json)\s*\n?(.*?)\n?\s*```', think_content, flags=_re.DOTALL)
            for block in action_blocks:
                rescued_actions.append(f"\n```action\n{block}\n```\n")
        raw_content = _re.sub(r'<think>.*?</think>', '', raw_content, flags=_re.DOTALL).strip()
        if rescued_actions:
            raw_content = raw_content + "\n" + "\n".join(rescued_actions)
        return raw_content


def parse_actions(reply: str) -> tuple[str, list[dict]]:
    """从模型回复中提取action指令和纯文本回复"""
    import re

    actions = []
    clean_reply = reply

    pattern = r'```action\s*\n?(.*?)\n?\s*```'
    matches = re.findall(pattern, reply, re.DOTALL)

    if not matches:
        pattern2 = r'```json\s*\n?(.*?)\n?\s*```'
        json_matches = re.findall(pattern2, reply, re.DOTALL)
        for match in json_matches:
            try:
                obj = json.loads(match.strip())
                if isinstance(obj, dict) and "type" in obj and "data" in obj:
                    matches.append(match)
            except json.JSONDecodeError:
                pass

    for match in matches:
        try:
            action = json.loads(match.strip())
            actions.append(action)
        except json.JSONDecodeError:
            pass

    clean_reply = re.sub(r'```(?:action|json)\s*\n?.*?\n?\s*```', '', reply, flags=re.DOTALL).strip()

    return clean_reply, actions
