
from sqlalchemy.orm import Session
from .models import (
    TestItem,
    TestTemplate,
    TemplateItem,
    EvidenceSource,
    ReferenceStandard,
    TrainingAdviceRule,
    Student,
)
from .scoring import population_from_age


ITEMS = [
    {"id": "sprint30", "item_name": "30米冲刺", "dimension": "速度", "unit": "秒", "direction": "lower", "test_protocol": "记录30米直线冲刺完成时间。"},
    {"id": "sprint10", "item_name": "10米启动", "dimension": "速度", "unit": "秒", "direction": "lower", "test_protocol": "记录10米启动加速完成时间。"},
    {"id": "tRun", "item_name": "T字跑", "dimension": "灵敏", "unit": "秒", "direction": "lower", "test_protocol": "记录T字路线移动完成时间。"},
    {"id": "505", "item_name": "505变向", "dimension": "灵敏", "unit": "秒", "direction": "lower", "test_protocol": "记录加速、急停、转身和返回时间。"},
    {"id": "verticalJump", "item_name": "纵跳", "dimension": "爆发力", "unit": "cm", "direction": "higher", "test_protocol": "记录原地垂直起跳高度。"},
    {"id": "broadJump", "item_name": "立定跳远", "dimension": "爆发力", "unit": "cm", "direction": "higher", "test_protocol": "记录双脚起跳向前跳跃距离。"},
    {"id": "plank", "item_name": "平板支撑", "dimension": "核心稳定", "unit": "秒", "direction": "higher", "test_protocol": "记录标准姿势保持时间。"},
    {"id": "sitReach", "item_name": "坐位体前屈", "dimension": "柔韧", "unit": "cm", "direction": "higher", "test_protocol": "记录坐位前屈最大距离。"},
    {"id": "yoyo", "item_name": "Yo-Yo间歇恢复测试", "dimension": "耐力", "unit": "m", "direction": "higher", "test_protocol": "记录间歇耐力测试距离。"},
    {"id": "singleLeg", "item_name": "单腿稳定测试", "dimension": "动作质量", "unit": "分", "direction": "higher", "test_protocol": "评估单腿站立、下蹲或动态控制质量。"},
    {"id": "ankleMobility", "item_name": "踝关节活动度", "dimension": "活动度", "unit": "cm", "direction": "higher", "test_protocol": "记录膝触墙测试距离。"},
    {"id": "thoracicRotation", "item_name": "胸椎旋转", "dimension": "旋转能力", "unit": "度", "direction": "higher", "test_protocol": "记录胸椎左右旋转角度。"},
    {"id": "shoulderMobility", "item_name": "肩关节活动度", "dimension": "活动度", "unit": "分", "direction": "higher", "test_protocol": "评估肩关节灵活性与控制。"},
    {"id": "grip", "item_name": "握力", "dimension": "力量", "unit": "kg", "direction": "higher", "test_protocol": "记录优势手最大握力。"},
]

TEMPLATES = [
    ("swim-youth", "游泳体能体测课", "游泳", "青少年", 7, 18, ["plank", "sitReach", "shoulderMobility", "ankleMobility", "thoracicRotation", "verticalJump", "yoyo"]),
    ("basket-youth", "篮球体能体测课", "篮球", "青少年", 7, 18, ["sprint30", "tRun", "505", "verticalJump", "broadJump", "plank", "sitReach", "yoyo"]),
    ("volley-youth", "排球体能体测课", "排球", "青少年", 7, 18, ["tRun", "verticalJump", "broadJump", "shoulderMobility", "plank", "singleLeg", "sitReach"]),
    ("tennis-youth", "网球体能体测课", "网球", "青少年", 7, 18, ["sprint10", "tRun", "505", "plank", "thoracicRotation", "singleLeg", "yoyo"]),
    ("baseball-youth", "棒球体能体测课", "棒球", "青少年", 7, 18, ["sprint10", "verticalJump", "plank", "shoulderMobility", "thoracicRotation", "ankleMobility", "grip"]),
    ("softball-youth", "垒球体能体测课", "垒球", "青少年", 7, 18, ["sprint10", "505", "verticalJump", "plank", "shoulderMobility", "thoracicRotation", "grip"]),
    ("hockey-youth", "冰球体能体测课", "冰球", "青少年", 7, 18, ["sprint10", "505", "verticalJump", "plank", "singleLeg", "ankleMobility", "yoyo"]),
    ("football-youth", "足球体能体测课", "足球", "青少年", 7, 18, ["sprint10", "sprint30", "505", "verticalJump", "singleLeg", "ankleMobility", "plank", "yoyo"]),
    ("golf-adult", "高尔夫体能体测课", "高尔夫", "成人", 18, 65, ["thoracicRotation", "shoulderMobility", "ankleMobility", "plank", "singleLeg", "grip", "sitReach"]),
]


def seed_demo_data(db: Session):
    if db.query(TestItem).first():
        return

    for data in ITEMS:
        db.add(TestItem(**data))
    db.flush()

    for tid, name, sport, population, age_min, age_max, item_ids in TEMPLATES:
        tpl = TestTemplate(
            id=tid,
            template_name=name,
            sport_type=sport,
            population_type=population,
            gender_applicable="通用",
            age_min=age_min,
            age_max=age_max,
            version="V1.0",
            description=f"{sport}专项第一版测试模板",
        )
        db.add(tpl)
        db.flush()
        for idx, item_id in enumerate(item_ids):
            db.add(TemplateItem(template_id=tid, test_item_id=item_id, weight=1.0, display_order=idx + 1))

    source = EvidenceSource(
        source_name="V1演示参考标准库：正式使用前必须由机构替换为审核后的国内外标准与机构自有数据",
        source_type="机构标准",
        source_level="D",
        year=2026,
        country_or_region="内部",
        reliability_note="演示标准，仅用于系统流程验证。",
    )
    db.add(source)
    db.flush()

    # 演示参考值：青少年13-15岁，男/女通用为主。正式版应细分年龄、性别、专项、来源。
    standards = {
        "sprint30": ("lower", [(None, 4.5, 95, "优秀"), (4.5, 4.9, 85, "良好"), (4.9, 5.3, 75, "一般"), (5.3, 5.7, 65, "待提升"), (5.7, None, 55, "明显不足")]),
        "sprint10": ("lower", [(None, 1.9, 95, "优秀"), (1.9, 2.1, 85, "良好"), (2.1, 2.3, 75, "一般"), (2.3, 2.5, 65, "待提升"), (2.5, None, 55, "明显不足")]),
        "tRun": ("lower", [(None, 10.3, 95, "优秀"), (10.3, 11.1, 85, "良好"), (11.1, 11.9, 75, "一般"), (11.9, 12.8, 65, "待提升"), (12.8, None, 55, "明显不足")]),
        "505": ("lower", [(None, 2.6, 95, "优秀"), (2.6, 2.9, 85, "良好"), (2.9, 3.2, 75, "一般"), (3.2, 3.5, 65, "待提升"), (3.5, None, 55, "明显不足")]),
        "verticalJump": ("higher", [(55, None, 95, "优秀"), (45, 55, 85, "良好"), (35, 45, 75, "一般"), (25, 35, 65, "待提升"), (None, 25, 55, "明显不足")]),
        "broadJump": ("higher", [(230, None, 95, "优秀"), (205, 230, 85, "良好"), (180, 205, 75, "一般"), (155, 180, 65, "待提升"), (None, 155, 55, "明显不足")]),
        "plank": ("higher", [(150, None, 95, "优秀"), (110, 150, 85, "良好"), (75, 110, 75, "一般"), (45, 75, 65, "待提升"), (None, 45, 55, "明显不足")]),
        "sitReach": ("higher", [(16, None, 95, "优秀"), (10, 16, 85, "良好"), (5, 10, 75, "一般"), (0, 5, 65, "待提升"), (None, 0, 55, "明显不足")]),
        "yoyo": ("higher", [(1600, None, 95, "优秀"), (1200, 1600, 85, "良好"), (800, 1200, 75, "一般"), (500, 800, 65, "待提升"), (None, 500, 55, "明显不足")]),
        "singleLeg": ("higher", [(90, None, 95, "优秀"), (80, 90, 85, "良好"), (70, 80, 75, "一般"), (60, 70, 65, "待提升"), (None, 60, 55, "明显不足")]),
        "ankleMobility": ("higher", [(12, None, 95, "优秀"), (9, 12, 85, "良好"), (6, 9, 75, "一般"), (4, 6, 65, "待提升"), (None, 4, 55, "明显不足")]),
        "thoracicRotation": ("higher", [(60, None, 95, "优秀"), (50, 60, 85, "良好"), (40, 50, 75, "一般"), (30, 40, 65, "待提升"), (None, 30, 55, "明显不足")]),
        "shoulderMobility": ("higher", [(90, None, 95, "优秀"), (80, 90, 85, "良好"), (70, 80, 75, "一般"), (60, 70, 65, "待提升"), (None, 60, 55, "明显不足")]),
        "grip": ("higher", [(45, None, 95, "优秀"), (35, 45, 85, "良好"), (28, 35, 75, "一般"), (20, 28, 65, "待提升"), (None, 20, 55, "明显不足")]),
    }

    for item_id, (direction, rows) in standards.items():
        for vmin, vmax, score, level in rows:
            db.add(
                ReferenceStandard(
                    test_item_id=item_id,
                    source_id=source.id,
                    sport_type="通用",
                    population_type="青少年",
                    gender="通用",
                    age_min=13,
                    age_max=15,
                    value_min=vmin,
                    value_max=vmax,
                    score=score,
                    level=level,
                    direction=direction,
                    sample_size=None,
                    sample_profile="演示样本",
                    confidence_score=50,
                    standard_version="V1.0-demo",
                    status="active",
                )
            )

    advice = [
        ("速度", "建议以短距离启动、跑姿技术和反应速度训练为主，控制训练量，避免疲劳状态下反复冲刺。"),
        ("灵敏", "建议加入T字跑、5-10-5折返跑、反应变向和落地控制训练，重点提升动作质量。"),
        ("爆发力", "建议以跳跃技术、落地控制、低强度弹跳和基础力量训练为主，不宜过早追求大重量。"),
        ("力量", "建议以自重深蹲、弓步蹲、臀桥、核心稳定等基础动作训练为主，优先建立正确动作模式。"),
        ("耐力", "建议采用间歇跑、游戏化耐力训练和专项移动耐力训练，避免单调大体量训练。"),
        ("柔韧", "建议加强髋、踝、腘绳肌和胸椎活动度训练，每次训练后安排10分钟拉伸。"),
        ("核心稳定", "建议加入平板支撑、死虫、鸟狗、单腿稳定等训练，提升躯干控制能力。"),
        ("动作质量", "建议优先修正基础动作模式，包括深蹲、弓步、落地和单腿控制。"),
        ("活动度", "建议重点改善髋、踝、肩和胸椎活动度，为专项技术发展打基础。"),
        ("旋转能力", "建议发展胸椎旋转、肩髋分离和核心控制，避免用腰椎代偿旋转。"),
    ]
    for dim, text in advice:
        db.add(
            TrainingAdviceRule(
                dimension=dim,
                population_type="青少年",
                sport_type="通用",
                score_min=0,
                score_max=75,
                advice_text=text,
                priority=10,
            )
        )

    student = Student(
        name="张三",
        gender="男",
        age=14,
        population_type=population_from_age(14),
        height_cm=168,
        weight_kg=58,
        bmi=20.5,
        sport_type="篮球",
        training_level="普通",
        injury_history="无明显伤病",
    )
    db.add(student)

    db.commit()
