
from collections import defaultdict
from sqlalchemy.orm import Session
from .models import Student, TestTemplate, TestItem, ReferenceStandard, TrainingAdviceRule


def population_from_age(age: int) -> str:
    return "青少年" if age < 18 else "成人"


def level_from_score(score: float) -> str:
    if score >= 90:
        return "优秀"
    if score >= 80:
        return "良好"
    if score >= 70:
        return "一般"
    if score >= 60:
        return "待提升"
    return "明显不足"


def reference_text(std: ReferenceStandard, item: TestItem) -> str:
    if not std:
        return "暂无匹配参考值"
    if item.direction == "lower":
        if std.value_min is None and std.value_max is not None:
            return f"≤{std.value_max}{item.unit}"
        if std.value_min is not None and std.value_max is not None:
            return f"{std.value_min}-{std.value_max}{item.unit}"
        if std.value_min is not None and std.value_max is None:
            return f">{std.value_min}{item.unit}"
    elif item.direction == "higher":
        if std.value_min is not None and std.value_max is None:
            return f"≥{std.value_min}{item.unit}"
        if std.value_min is not None and std.value_max is not None:
            return f"{std.value_min}-{std.value_max}{item.unit}"
        if std.value_min is None and std.value_max is not None:
            return f"<{std.value_max}{item.unit}"
    else:
        return f"{std.value_min}-{std.value_max}{item.unit}"
    return "参考区间未设置完整"


def value_matches(value: float, std: ReferenceStandard, direction: str) -> bool:
    low = std.value_min
    high = std.value_max
    if direction == "lower":
        if low is None and high is not None:
            return value <= high
        if low is not None and high is not None:
            return low < value <= high
        if low is not None and high is None:
            return value > low
    if direction == "higher":
        if low is not None and high is None:
            return value >= low
        if low is not None and high is not None:
            return low <= value < high
        if low is None and high is not None:
            return value < high
    if direction == "range":
        if low is not None and high is not None:
            return low <= value <= high
    return False


def find_reference(db: Session, item: TestItem, student: Student, template: TestTemplate, value: float):
    query = (
        db.query(ReferenceStandard)
        .filter(ReferenceStandard.test_item_id == item.id)
        .filter(ReferenceStandard.status == "active")
        .filter(ReferenceStandard.age_min <= student.age)
        .filter(ReferenceStandard.age_max >= student.age)
        .filter(ReferenceStandard.population_type.in_([student.population_type, "通用"]))
        .filter(ReferenceStandard.gender.in_([student.gender, "通用"]))
        .filter(ReferenceStandard.direction == item.direction)
        .order_by(ReferenceStandard.confidence_score.desc())
    )

    candidates = query.all()

    # 优先同专项，其次通用
    sorted_candidates = sorted(
        candidates,
        key=lambda s: (
            1 if s.sport_type == template.sport_type else 0,
            1 if s.gender == student.gender else 0,
            1 if s.population_type == student.population_type else 0,
            s.confidence_score or 0,
        ),
        reverse=True,
    )

    for std in sorted_candidates:
        if std.sport_type not in [template.sport_type, "通用"]:
            continue
        if value_matches(value, std, item.direction):
            return std

    return None


def score_and_interpret(db: Session, item: TestItem, student: Student, template: TestTemplate, value: float):
    std = find_reference(db, item, student, template, value)
    if std:
        score = float(std.score)
        level = std.level
        ref = reference_text(std, item)
    else:
        score = 0
        level = "未评分"
        ref = "暂无匹配参考值"

    if score >= 80:
        interpretation = f"{item.dimension}表现较好，当前项目达到{level}水平。"
    elif score >= 60:
        interpretation = f"{item.dimension}仍有提升空间，建议结合专项需求继续训练。"
    elif score > 0:
        interpretation = f"{item.dimension}低于当前参考水平，是下一阶段需要重点改善的方向。"
    else:
        interpretation = "未找到可用参考值，需人工确认。"

    return {
        "score": score,
        "level": level,
        "reference": std,
        "reference_text": ref,
        "interpretation": interpretation,
    }


def build_report_text(db: Session, student: Student, template: TestTemplate, result_rows: list):
    dimension_scores = defaultdict(list)
    for row in result_rows:
        if row["score"] > 0:
            dimension_scores[row["dimension"]].append(row["score"])

    dims = []
    for dim, scores in dimension_scores.items():
        dims.append({"dimension": dim, "score": round(sum(scores) / len(scores), 1)})

    if dims:
        total = round(sum(d["score"] for d in dims) / len(dims), 1)
    else:
        total = 0

    strong = [d for d in dims if d["score"] >= 85]
    weak = [d for d in dims if d["score"] < 75]

    overall = level_from_score(total)

    strong_text = "、".join([d["dimension"] for d in strong]) if strong else "暂无特别突出的优势维度"
    weak_text = "、".join([d["dimension"] for d in weak]) if weak else "暂无明显短板"

    conclusion = (
        f"本次测试显示，{student.name}的整体体能水平为{overall}，综合得分{total}分。"
        f"优势能力主要为{strong_text}；需要优先关注的方向为{weak_text}。"
        f"本报告基于{student.population_type}/{student.gender}/{student.age}岁/{template.sport_type}专项模板生成，"
        f"正式发送前建议教练结合测试过程、动作质量和伤病情况进行人工确认。"
    )

    advice_parts = []
    for d in sorted(weak, key=lambda x: x["score"])[:3]:
        rules = (
            db.query(TrainingAdviceRule)
            .filter(TrainingAdviceRule.dimension == d["dimension"])
            .filter(TrainingAdviceRule.score_min <= d["score"])
            .filter(TrainingAdviceRule.score_max >= d["score"])
            .filter(TrainingAdviceRule.is_active == True)
            .order_by(TrainingAdviceRule.priority.desc())
            .all()
        )
        matched = None
        for rule in rules:
            if rule.population_type in [student.population_type, "通用"] and rule.sport_type in [template.sport_type, "通用"]:
                matched = rule
                break
        if matched:
            advice_parts.append(f"{d['dimension']}：{matched.advice_text}")
        else:
            advice_parts.append(f"{d['dimension']}：建议根据专项需求进行针对性训练，并在4-6周后复测。")

    if not advice_parts:
        advice_parts.append("各维度表现相对均衡，建议进入专项强化阶段，并定期复测观察变化。")

    auto_advice = "\n".join(advice_parts)
    return total, overall, conclusion, auto_advice
