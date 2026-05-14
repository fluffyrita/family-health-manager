import re
from typing import Optional


REPORT_KEYWORDS = {
    "blood_routine": ["白细胞", "红细胞", "血红蛋白", "血小板", "血常规", "WBC", "RBC", "HGB", "PLT"],
    "liver_function": ["谷丙转氨酶", "谷草转氨酶", "胆红素", "白蛋白", "肝功能", "ALT", "AST", "GGT"],
    "kidney_function": ["肌酐", "尿素氮", "尿酸", "肾功能", "CREA", "BUN", "UA"],
    "lipids": ["胆固醇", "甘油三酯", "高密度", "低密度", "血脂", "TC", "TG", "HDL", "LDL"],
    "blood_sugar": ["血糖", "糖化血红蛋白", "葡萄糖", "HbA1c", "GLU"],
    "thyroid": ["甲状腺", "TSH", "T3", "T4", "FT3", "FT4"],
    "urinalysis": ["尿常规", "尿蛋白", "尿糖", "尿隐血", "尿pH"],
}

METRIC_PATTERNS = [
    # Pattern: metric_name ... value unit (reference_range)
    re.compile(r'(?P<name>[一-龥A-Za-z0-9%]+)\s+(?P<value>[\d.]+)\s*(?P<unit>[A-Za-z0-9^/%μ·]+)?\s*(?P<ref>[\d.]+-[\d.]+)?'),
    # Pattern: metric_name: value
    re.compile(r'(?P<name>[一-龥A-Za-z0-9]+)[：:]\s*(?P<value>[\d.]+)\s*(?P<unit>[A-Za-z0-9^/%μ·]*)'),
    # Pattern: abbreviation value unit ref
    re.compile(r'(?P<name>[A-Za-z]+[0-9%]*)\s+(?P<value>[\d.]+)\s+(?P<unit>[^\s]+)\s+(?P<ref>[\d.]+-[\d.]+)'),
]

KNOWN_METRICS = {
    "白细胞": ("WBC", "10^9/L"),
    "红细胞": ("RBC", "10^12/L"),
    "血红蛋白": ("HGB", "g/L"),
    "血小板": ("PLT", "10^9/L"),
    "谷丙转氨酶": ("ALT", "U/L"),
    "谷草转氨酶": ("AST", "U/L"),
    "谷氨酰转肽酶": ("GGT", "U/L"),
    "总胆红素": ("TBIL", "μmol/L"),
    "直接胆红素": ("DBIL", "μmol/L"),
    "白蛋白": ("ALB", "g/L"),
    "总蛋白": ("TP", "g/L"),
    "肌酐": ("CREA", "μmol/L"),
    "尿素氮": ("BUN", "mmol/L"),
    "尿酸": ("UA", "μmol/L"),
    "总胆固醇": ("TC", "mmol/L"),
    "甘油三酯": ("TG", "mmol/L"),
    "高密度脂蛋白": ("HDL-C", "mmol/L"),
    "低密度脂蛋白": ("LDL-C", "mmol/L"),
    "空腹血糖": ("FPG", "mmol/L"),
    "糖化血红蛋白": ("HbA1c", "%"),
    "促甲状腺激素": ("TSH", "mIU/L"),
    "游离T3": ("FT3", "pmol/L"),
    "游离T4": ("FT4", "pmol/L"),
    "收缩压": ("SBP", "mmHg"),
    "舒张压": ("DBP", "mmHg"),
    "心率": ("HR", "次/分"),
}

EN_TO_CN = {v[0]: k for k, v in KNOWN_METRICS.items()}


class ParserService:
    def detect_report_type(self, text: str) -> Optional[str]:
        scores = {}
        for report_type, keywords in REPORT_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[report_type] = score
        if not scores:
            return None
        return max(scores, key=scores.get)

    def parse(self, text: str) -> dict:
        if not text:
            return {"report_type": None, "metrics": []}

        report_type = self.detect_report_type(text)
        metrics = []
        seen = set()

        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            for pattern in METRIC_PATTERNS:
                match = pattern.search(line)
                if match:
                    name = match.group("name").strip()
                    value_str = match.group("value")
                    unit = match.groupdict().get("unit", "") or ""
                    ref = match.groupdict().get("ref", "") or ""

                    metric_info = KNOWN_METRICS.get(name)
                    if not metric_info and name in EN_TO_CN:
                        metric_info = KNOWN_METRICS.get(EN_TO_CN[name])
                        name = EN_TO_CN[name]
                    if not metric_info:
                        for cn_name, (en_name, _) in KNOWN_METRICS.items():
                            if en_name.lower() == name.lower() or cn_name in name:
                                metric_info = KNOWN_METRICS[cn_name]
                                name = cn_name
                                break

                    if metric_info and name not in seen:
                        seen.add(name)
                        try:
                            value_numeric = float(value_str)
                        except (ValueError, TypeError):
                            value_numeric = None

                        metrics.append({
                            "metric_name": name,
                            "metric_name_en": metric_info[0],
                            "value": value_str,
                            "value_numeric": value_numeric,
                            "unit": unit or metric_info[1],
                            "reference_range": ref,
                            "is_abnormal": None,
                        })
                    break

        return {"report_type": report_type, "metrics": metrics}


parser_service = ParserService()
