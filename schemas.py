
from datetime import date
from typing import Dict, List, Optional
from pydantic import BaseModel


class StudentCreate(BaseModel):
    name: str
    gender: str
    age: int
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    sport_type: Optional[str] = None
    training_level: str = "普通"
    training_years: float = 0
    injury_history: str = ""
    health_notes: str = ""


class StudentOut(StudentCreate):
    id: str
    population_type: str
    bmi: Optional[float] = None

    class Config:
        from_attributes = True


class TestItemCreate(BaseModel):
    item_name: str
    dimension: str
    unit: str
    direction: str
    test_protocol: str = ""


class TestItemOut(TestItemCreate):
    id: str

    class Config:
        from_attributes = True


class TemplateOut(BaseModel):
    id: str
    template_name: str
    sport_type: str
    population_type: str
    gender_applicable: str
    age_min: int
    age_max: int
    version: str
    item_count: int = 0

    class Config:
        from_attributes = True


class TemplateDetailItem(BaseModel):
    id: str
    item_name: str
    dimension: str
    unit: str
    direction: str
    weight: float
    display_order: int
    test_protocol: str = ""


class TemplateDetail(BaseModel):
    id: str
    template_name: str
    sport_type: str
    population_type: str
    gender_applicable: str
    age_min: int
    age_max: int
    version: str
    items: List[TemplateDetailItem]


class GenerateReportRequest(BaseModel):
    student_id: str
    template_id: str
    test_date: Optional[date] = None
    results: Dict[str, float]


class TestResultOut(BaseModel):
    test_item_id: str
    item_name: str
    dimension: str
    raw_value: Optional[float]
    unit: str
    score: float
    level: str
    reference_text: str
    interpretation: str


class ReportOut(BaseModel):
    record_id: str
    student_id: str
    template_id: str
    total_score: float
    overall_level: str
    auto_conclusion: str
    manual_conclusion: str
    auto_advice: str
    manual_advice: str
    report_status: str
    reviewer: str
    review_notes: str
    results: List[TestResultOut]


class ReviewReportRequest(BaseModel):
    manual_conclusion: str = ""
    manual_advice: str = ""
    review_notes: str = ""
    reviewer: str = ""
    report_status: str = "待审核"
