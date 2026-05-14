SEED_CATEGORIES = [
    {
        "name": "血常规",
        "name_en": "blood_routine",
        "description": "血液常规检查",
        "display_order": 1,
        "metrics": [
            {"name": "白细胞计数", "name_en": "WBC", "unit": "10^9/L", "reference_low": 3.5, "reference_high": 9.5},
            {"name": "红细胞计数", "name_en": "RBC", "unit": "10^12/L", "reference_low": 3.8, "reference_high": 5.1, "gender_specific": True, "ref_low_male": 4.3, "ref_high_male": 5.8, "ref_low_female": 3.8, "ref_high_female": 5.1},
            {"name": "血红蛋白", "name_en": "HGB", "unit": "g/L", "reference_low": 115, "reference_high": 150, "gender_specific": True, "ref_low_male": 130, "ref_high_male": 175, "ref_low_female": 115, "ref_high_female": 150},
            {"name": "血小板计数", "name_en": "PLT", "unit": "10^9/L", "reference_low": 125, "reference_high": 350},
            {"name": "红细胞压积", "name_en": "HCT", "unit": "%", "reference_low": 35, "reference_high": 45},
            {"name": "平均红细胞体积", "name_en": "MCV", "unit": "fL", "reference_low": 82, "reference_high": 100},
            {"name": "中性粒细胞百分比", "name_en": "NEUT%", "unit": "%", "reference_low": 40, "reference_high": 75},
            {"name": "淋巴细胞百分比", "name_en": "LYMPH%", "unit": "%", "reference_low": 20, "reference_high": 50},
        ],
    },
    {
        "name": "肝功能",
        "name_en": "liver_function",
        "description": "肝脏功能检查",
        "display_order": 2,
        "metrics": [
            {"name": "谷丙转氨酶", "name_en": "ALT", "unit": "U/L", "reference_low": 0, "reference_high": 40},
            {"name": "谷草转氨酶", "name_en": "AST", "unit": "U/L", "reference_low": 0, "reference_high": 40},
            {"name": "谷氨酰转肽酶", "name_en": "GGT", "unit": "U/L", "reference_low": 0, "reference_high": 60},
            {"name": "总胆红素", "name_en": "TBIL", "unit": "μmol/L", "reference_low": 0, "reference_high": 21},
            {"name": "直接胆红素", "name_en": "DBIL", "unit": "μmol/L", "reference_low": 0, "reference_high": 8},
            {"name": "白蛋白", "name_en": "ALB", "unit": "g/L", "reference_low": 40, "reference_high": 55},
            {"name": "总蛋白", "name_en": "TP", "unit": "g/L", "reference_low": 65, "reference_high": 85},
            {"name": "碱性磷酸酶", "name_en": "ALP", "unit": "U/L", "reference_low": 45, "reference_high": 125},
        ],
    },
    {
        "name": "肾功能",
        "name_en": "kidney_function",
        "description": "肾脏功能检查",
        "display_order": 3,
        "metrics": [
            {"name": "肌酐", "name_en": "CREA", "unit": "μmol/L", "reference_low": 44, "reference_high": 133, "gender_specific": True, "ref_low_male": 57, "ref_high_male": 111, "ref_low_female": 44, "ref_high_female": 97},
            {"name": "尿素氮", "name_en": "BUN", "unit": "mmol/L", "reference_low": 2.6, "reference_high": 7.5},
            {"name": "尿酸", "name_en": "UA", "unit": "μmol/L", "reference_low": 150, "reference_high": 420, "gender_specific": True, "ref_low_male": 208, "ref_high_male": 428, "ref_low_female": 155, "ref_high_female": 357},
            {"name": "胱抑素C", "name_en": "CysC", "unit": "mg/L", "reference_low": 0.51, "reference_high": 1.09},
        ],
    },
    {
        "name": "血脂",
        "name_en": "lipids",
        "description": "血脂检查",
        "display_order": 4,
        "metrics": [
            {"name": "总胆固醇", "name_en": "TC", "unit": "mmol/L", "reference_low": 0, "reference_high": 5.18},
            {"name": "甘油三酯", "name_en": "TG", "unit": "mmol/L", "reference_low": 0, "reference_high": 1.7},
            {"name": "高密度脂蛋白", "name_en": "HDL-C", "unit": "mmol/L", "reference_low": 1.04, "reference_high": 9.9},
            {"name": "低密度脂蛋白", "name_en": "LDL-C", "unit": "mmol/L", "reference_low": 0, "reference_high": 3.37},
        ],
    },
    {
        "name": "血糖",
        "name_en": "blood_sugar",
        "description": "血糖相关检查",
        "display_order": 5,
        "metrics": [
            {"name": "空腹血糖", "name_en": "FPG", "unit": "mmol/L", "reference_low": 3.9, "reference_high": 6.1},
            {"name": "糖化血红蛋白", "name_en": "HbA1c", "unit": "%", "reference_low": 4.0, "reference_high": 6.0},
            {"name": "餐后2小时血糖", "name_en": "2hPG", "unit": "mmol/L", "reference_low": 3.9, "reference_high": 7.8},
        ],
    },
    {
        "name": "甲状腺功能",
        "name_en": "thyroid",
        "description": "甲状腺功能检查",
        "display_order": 6,
        "metrics": [
            {"name": "促甲状腺激素", "name_en": "TSH", "unit": "mIU/L", "reference_low": 0.27, "reference_high": 4.2},
            {"name": "游离T3", "name_en": "FT3", "unit": "pmol/L", "reference_low": 3.1, "reference_high": 6.8},
            {"name": "游离T4", "name_en": "FT4", "unit": "pmol/L", "reference_low": 12, "reference_high": 22},
        ],
    },
    {
        "name": "尿常规",
        "name_en": "urinalysis",
        "description": "尿液常规检查",
        "display_order": 7,
        "metrics": [
            {"name": "尿蛋白", "name_en": "PRO", "unit": "", "data_type": "text", "reference_text": "阴性(-)"},
            {"name": "尿糖", "name_en": "GLU", "unit": "", "data_type": "text", "reference_text": "阴性(-)"},
            {"name": "尿隐血", "name_en": "BLD", "unit": "", "data_type": "text", "reference_text": "阴性(-)"},
            {"name": "尿pH", "name_en": "pH", "unit": "", "reference_low": 4.6, "reference_high": 8.0},
        ],
    },
    {
        "name": "血压心率",
        "name_en": "vitals",
        "description": "基本生命体征",
        "display_order": 8,
        "metrics": [
            {"name": "收缩压", "name_en": "SBP", "unit": "mmHg", "reference_low": 90, "reference_high": 140},
            {"name": "舒张压", "name_en": "DBP", "unit": "mmHg", "reference_low": 60, "reference_high": 90},
            {"name": "心率", "name_en": "HR", "unit": "次/分", "reference_low": 60, "reference_high": 100},
        ],
    },
    {
        "name": "电解质",
        "name_en": "electrolytes",
        "description": "血清电解质检查",
        "display_order": 9,
        "metrics": [
            {"name": "钾", "name_en": "K", "unit": "mmol/L", "reference_low": 3.5, "reference_high": 5.3},
            {"name": "钠", "name_en": "Na", "unit": "mmol/L", "reference_low": 137, "reference_high": 147},
            {"name": "氯", "name_en": "Cl", "unit": "mmol/L", "reference_low": 99, "reference_high": 110},
            {"name": "钙", "name_en": "Ca", "unit": "mmol/L", "reference_low": 2.11, "reference_high": 2.52},
            {"name": "磷", "name_en": "P", "unit": "mmol/L", "reference_low": 0.85, "reference_high": 1.51},
            {"name": "镁", "name_en": "Mg", "unit": "mmol/L", "reference_low": 0.75, "reference_high": 1.02},
            {"name": "二氧化碳结合力", "name_en": "CO2CP", "unit": "mmol/L", "reference_low": 22, "reference_high": 29},
        ],
    },
    {
        "name": "心肌酶谱",
        "name_en": "cardiac_enzymes",
        "description": "心肌酶及相关检查",
        "display_order": 10,
        "metrics": [
            {"name": "肌酸激酶", "name_en": "CK", "unit": "U/L", "reference_low": 24, "reference_high": 195, "gender_specific": True, "ref_low_male": 38, "ref_high_male": 174, "ref_low_female": 24, "ref_high_female": 170},
            {"name": "乳酸脱氢酶", "name_en": "LDH", "unit": "U/L", "reference_low": 120, "reference_high": 250},
            {"name": "肌酸激酶同工酶", "name_en": "CK-MB", "unit": "U/L", "reference_low": 0, "reference_high": 24},
        ],
    },
    {
        "name": "其他生化",
        "name_en": "other_biochemistry",
        "description": "其他常见生化指标",
        "display_order": 11,
        "metrics": [
            {"name": "球蛋白", "name_en": "GLB", "unit": "g/L", "reference_low": 20, "reference_high": 40},
            {"name": "白球比", "name_en": "A/G", "unit": "", "reference_low": 1.2, "reference_high": 2.4},
            {"name": "载脂蛋白A1", "name_en": "ApoA1", "unit": "g/L", "reference_low": 1.0, "reference_high": 1.6},
            {"name": "载脂蛋白B", "name_en": "ApoB", "unit": "g/L", "reference_low": 0.66, "reference_high": 1.33},
        ],
    },
    {
        "name": "FibroScan",
        "name_en": "fibroscan",
        "description": "FibroScan肝脏弹性检测",
        "display_order": 12,
        "metrics": [
            {"name": "CAP Median", "name_en": "CAP_Median", "unit": "dB/m", "reference_low": 0, "reference_high": 238},
            {"name": "E Median", "name_en": "E_Median", "unit": "kPa", "reference_low": 0, "reference_high": 7.0},
            {"name": "IQR/Med", "name_en": "IQR_Med", "unit": "", "reference_low": 0, "reference_high": 0.30},
        ],
    },
]


def seed_database(db):
    from app.models.health_category import HealthCategory, MetricDefinition

    existing = db.query(HealthCategory).first()
    if existing:
        return

    for cat_data in SEED_CATEGORIES:
        metrics_data = cat_data.pop("metrics")
        category = HealthCategory(
            name=cat_data["name"],
            name_en=cat_data["name_en"],
            description=cat_data.get("description"),
            display_order=cat_data.get("display_order", 0),
        )
        db.add(category)
        db.flush()

        for m in metrics_data:
            metric = MetricDefinition(
                category_id=category.id,
                name=m["name"],
                name_en=m["name_en"],
                unit=m.get("unit", ""),
                reference_low=m.get("reference_low"),
                reference_high=m.get("reference_high"),
                reference_text=m.get("reference_text"),
                data_type=m.get("data_type", "numeric"),
                gender_specific=m.get("gender_specific", False),
                ref_low_male=m.get("ref_low_male"),
                ref_high_male=m.get("ref_high_male"),
                ref_low_female=m.get("ref_low_female"),
                ref_high_female=m.get("ref_high_female"),
            )
            db.add(metric)

    db.commit()


def seed_metric_groups(db):
    import json
    from app.models.member_metric_group import MemberMetricGroup
    from app.models.member import FamilyMember

    existing = db.query(MemberMetricGroup).first()
    if existing:
        return

    members = db.query(FamilyMember).all()
    member_map = {m.name: m.id for m in members}

    groups_config = {}

    for member_name, groups in groups_config.items():
        member_id = member_map.get(member_name)
        if not member_id:
            continue
        for g in groups:
            group = MemberMetricGroup(
                member_id=member_id,
                name=g["name"],
                description=g["description"],
                category_ids=json.dumps(g["category_ids"]),
                display_order=g["order"],
                is_other=g.get("is_other", False),
                section=g.get("section", "metrics"),
            )
            db.add(group)

    db.commit()
