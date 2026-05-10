
from datetime import date
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import (
    Student,
    TestItem,
    TestTemplate,
    TemplateItem,
    TestRecord,
    TestResult,
)
from .schemas import (
    StudentCreate,
    StudentOut,
    TestItemCreate,
    TestItemOut,
    TemplateOut,
    TemplateDetail,
    TemplateDetailItem,
    GenerateReportRequest,
    ReportOut,
    TestResultOut,
    ReviewReportRequest,
)
from .seed import seed_demo_data
from .scoring import population_from_age, score_and_interpret, build_report_text, reference_text

Base.metadata.create_all(bind=engine)

app = FastAPI(title="个体化体能评估与报告生成系统 V1", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    from .database import SessionLocal
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()


@app.get("/")
def root():
    return {"name": "个体化体能评估与报告生成系统 V1", "status": "ok"}


@app.get("/api/students", response_model=list[StudentOut])
def list_students(db: Session = Depends(get_db)):
    return db.query(Student).order_by(Student.created_at.desc()).all()


@app.post("/api/students", response_model=StudentOut)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    bmi = None
    if payload.height_cm and payload.weight_kg:
        bmi = round(payload.weight_kg / ((payload.height_cm / 100) ** 2), 1)

    student = Student(
        name=payload.name,
        gender=payload.gender,
        age=payload.age,
        population_type=population_from_age(payload.age),
        height_cm=payload.height_cm,
        weight_kg=payload.weight_kg,
        bmi=bmi,
        sport_type=payload.sport_type,
        training_level=payload.training_level,
        training_years=payload.training_years,
        injury_history=payload.injury_history,
        health_notes=payload.health_notes,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@app.get("/api/items", response_model=list[TestItemOut])
def list_items(db: Session = Depends(get_db)):
    return db.query(TestItem).filter(TestItem.is_active == True).all()


@app.post("/api/items", response_model=TestItemOut)
def create_item(payload: TestItemCreate, db: Session = Depends(get_db)):
    item = TestItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/api/templates", response_model=list[TemplateOut])
def list_templates(db: Session = Depends(get_db)):
    templates = db.query(TestTemplate).filter(TestTemplate.is_active == True).all()
    result = []
    for t in templates:
        result.append(
            TemplateOut(
                id=t.id,
                template_name=t.template_name,
                sport_type=t.sport_type,
                population_type=t.population_type,
                gender_applicable=t.gender_applicable,
                age_min=t.age_min,
                age_max=t.age_max,
                version=t.version,
                item_count=len(t.items),
            )
        )
    return result


@app.get("/api/templates/{template_id}", response_model=TemplateDetail)
def get_template(template_id: str, db: Session = Depends(get_db)):
    tpl = db.query(TestTemplate).filter(TestTemplate.id == template_id).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")

    sorted_items = sorted(tpl.items, key=lambda x: x.display_order)
    items = [
        TemplateDetailItem(
            id=ti.test_item.id,
            item_name=ti.test_item.item_name,
            dimension=ti.test_item.dimension,
            unit=ti.test_item.unit,
            direction=ti.test_item.direction,
            weight=ti.weight,
            display_order=ti.display_order,
            test_protocol=ti.test_item.test_protocol,
        )
        for ti in sorted_items
    ]

    return TemplateDetail(
        id=tpl.id,
        template_name=tpl.template_name,
        sport_type=tpl.sport_type,
        population_type=tpl.population_type,
        gender_applicable=tpl.gender_applicable,
        age_min=tpl.age_min,
        age_max=tpl.age_max,
        version=tpl.version,
        items=items,
    )


@app.post("/api/templates/{template_id}/items/{item_id}")
def add_item_to_template(template_id: str, item_id: str, db: Session = Depends(get_db)):
    tpl = db.query(TestTemplate).filter(TestTemplate.id == template_id).first()
    item = db.query(TestItem).filter(TestItem.id == item_id).first()
    if not tpl or not item:
        raise HTTPException(status_code=404, detail="Template or item not found")

    exists = (
        db.query(TemplateItem)
        .filter(TemplateItem.template_id == template_id)
        .filter(TemplateItem.test_item_id == item_id)
        .first()
    )
    if exists:
        return {"status": "already_exists"}

    max_order = max([x.display_order for x in tpl.items], default=0)
    db.add(TemplateItem(template_id=template_id, test_item_id=item_id, display_order=max_order + 1))
    db.commit()
    return {"status": "ok"}


@app.post("/api/reports/generate", response_model=ReportOut)
def generate_report(payload: GenerateReportRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == payload.student_id).first()
    template = db.query(TestTemplate).filter(TestTemplate.id == payload.template_id).first()

    if not student or not template:
        raise HTTPException(status_code=404, detail="Student or template not found")

    record = TestRecord(
        student_id=student.id,
        template_id=template.id,
        test_date=payload.test_date or date.today(),
        standard_version="V1.0-demo",
        report_status="待审核",
        review_notes="请人工核对测试数据、参考值匹配、伤病风险提示和训练建议后再确认报告。",
    )
    db.add(record)
    db.flush()

    result_rows_for_text = []
    out_results = []

    for ti in sorted(template.items, key=lambda x: x.display_order):
        item = ti.test_item
        value = payload.results.get(item.id)
        if value is None:
            continue

        evaluation = score_and_interpret(db, item, student, template, float(value))
        ref = evaluation["reference"]

        result = TestResult(
            record_id=record.id,
            test_item_id=item.id,
            raw_value=float(value),
            unit=item.unit,
            reference_standard_id=ref.id if ref else None,
            score=evaluation["score"],
            level=evaluation["level"],
            interpretation=evaluation["interpretation"],
        )
        db.add(result)

        result_rows_for_text.append(
            {
                "dimension": item.dimension,
                "score": evaluation["score"],
            }
        )

        out_results.append(
            TestResultOut(
                test_item_id=item.id,
                item_name=item.item_name,
                dimension=item.dimension,
                raw_value=float(value),
                unit=item.unit,
                score=evaluation["score"],
                level=evaluation["level"],
                reference_text=evaluation["reference_text"],
                interpretation=evaluation["interpretation"],
            )
        )

    total, overall, conclusion, advice = build_report_text(db, student, template, result_rows_for_text)
    record.total_score = total
    record.overall_level = overall
    record.auto_conclusion = conclusion
    record.auto_advice = advice

    db.commit()
    db.refresh(record)

    return ReportOut(
        record_id=record.id,
        student_id=student.id,
        template_id=template.id,
        total_score=record.total_score,
        overall_level=record.overall_level,
        auto_conclusion=record.auto_conclusion,
        manual_conclusion=record.manual_conclusion,
        auto_advice=record.auto_advice,
        manual_advice=record.manual_advice,
        report_status=record.report_status,
        reviewer=record.reviewer,
        review_notes=record.review_notes,
        results=out_results,
    )


@app.get("/api/reports/{record_id}", response_model=ReportOut)
def get_report(record_id: str, db: Session = Depends(get_db)):
    record = db.query(TestRecord).filter(TestRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Report not found")

    out_results = []
    for r in record.results:
        out_results.append(
            TestResultOut(
                test_item_id=r.test_item_id,
                item_name=r.item.item_name,
                dimension=r.item.dimension,
                raw_value=r.raw_value,
                unit=r.unit,
                score=r.score,
                level=r.level,
                reference_text=reference_text(r.reference, r.item) if r.reference else "暂无匹配参考值",
                interpretation=r.interpretation,
            )
        )

    return ReportOut(
        record_id=record.id,
        student_id=record.student_id,
        template_id=record.template_id,
        total_score=record.total_score,
        overall_level=record.overall_level,
        auto_conclusion=record.auto_conclusion,
        manual_conclusion=record.manual_conclusion,
        auto_advice=record.auto_advice,
        manual_advice=record.manual_advice,
        report_status=record.report_status,
        reviewer=record.reviewer,
        review_notes=record.review_notes,
        results=out_results,
    )


@app.patch("/api/reports/{record_id}/review", response_model=ReportOut)
def review_report(record_id: str, payload: ReviewReportRequest, db: Session = Depends(get_db)):
    record = db.query(TestRecord).filter(TestRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Report not found")

    record.manual_conclusion = payload.manual_conclusion
    record.manual_advice = payload.manual_advice
    record.review_notes = payload.review_notes
    record.reviewer = payload.reviewer
    record.report_status = payload.report_status

    db.commit()
    return get_report(record_id, db)
