
import uuid
from sqlalchemy import Column, String, Integer, Float, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


def uuid_str():
    return str(uuid.uuid4())


class Student(Base):
    __tablename__ = "students"

    id = Column(String, primary_key=True, default=uuid_str)
    name = Column(String(100), nullable=False)
    gender = Column(String(20), nullable=False)
    age = Column(Integer, nullable=False)
    population_type = Column(String(20), nullable=False)
    height_cm = Column(Float)
    weight_kg = Column(Float)
    bmi = Column(Float)
    sport_type = Column(String(50))
    training_level = Column(String(50), default="普通")
    training_years = Column(Float, default=0)
    injury_history = Column(Text, default="")
    health_notes = Column(Text, default="")
    maturity_status = Column(String(50), default="")
    created_at = Column(DateTime, server_default=func.now())


class TestItem(Base):
    __tablename__ = "test_items"

    id = Column(String, primary_key=True, default=uuid_str)
    item_name = Column(String(100), nullable=False)
    dimension = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)
    direction = Column(String(20), nullable=False)  # higher/lower/range
    data_type = Column(String(20), default="number")
    test_protocol = Column(Text, default="")
    equipment = Column(Text, default="")
    precautions = Column(Text, default="")
    is_active = Column(Boolean, default=True)


class TestTemplate(Base):
    __tablename__ = "test_templates"

    id = Column(String, primary_key=True, default=uuid_str)
    template_name = Column(String(100), nullable=False)
    sport_type = Column(String(50), nullable=False)
    population_type = Column(String(20), nullable=False)
    gender_applicable = Column(String(20), default="通用")
    age_min = Column(Integer, default=7)
    age_max = Column(Integer, default=65)
    training_level = Column(String(50), default="普通")
    version = Column(String(30), default="V1.0")
    description = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    items = relationship("TemplateItem", back_populates="template", cascade="all, delete-orphan")


class TemplateItem(Base):
    __tablename__ = "template_items"

    id = Column(String, primary_key=True, default=uuid_str)
    template_id = Column(String, ForeignKey("test_templates.id"))
    test_item_id = Column(String, ForeignKey("test_items.id"))
    required = Column(Boolean, default=True)
    weight = Column(Float, default=1.0)
    display_order = Column(Integer, default=0)
    report_visible = Column(Boolean, default=True)

    template = relationship("TestTemplate", back_populates="items")
    test_item = relationship("TestItem")


class EvidenceSource(Base):
    __tablename__ = "evidence_sources"

    id = Column(String, primary_key=True, default=uuid_str)
    source_name = Column(Text, nullable=False)
    source_type = Column(String(50), default="机构标准")
    source_level = Column(String(10), default="D")
    year = Column(Integer)
    country_or_region = Column(String(100), default="")
    organization = Column(Text, default="")
    doi = Column(Text, default="")
    url = Column(Text, default="")
    license_note = Column(Text, default="")
    reliability_note = Column(Text, default="")
    created_at = Column(DateTime, server_default=func.now())


class ReferenceStandard(Base):
    __tablename__ = "reference_standards"

    id = Column(String, primary_key=True, default=uuid_str)
    test_item_id = Column(String, ForeignKey("test_items.id"))
    source_id = Column(String, ForeignKey("evidence_sources.id"))

    sport_type = Column(String(50), default="通用")
    population_type = Column(String(20), default="青少年")
    gender = Column(String(20), default="通用")
    age_min = Column(Integer, default=7)
    age_max = Column(Integer, default=65)
    maturity_status = Column(String(50), default="")
    training_level = Column(String(50), default="普通")

    value_min = Column(Float, nullable=True)
    value_max = Column(Float, nullable=True)
    score = Column(Integer, nullable=False)
    level = Column(String(30), nullable=False)
    direction = Column(String(20), nullable=False)

    sample_size = Column(Integer, nullable=True)
    sample_profile = Column(Text, default="")
    test_protocol = Column(Text, default="")
    confidence_score = Column(Float, default=60)

    standard_version = Column(String(30), default="V1.0")
    status = Column(String(20), default="active")  # candidate/reviewed/active/deprecated
    reviewer = Column(String(100), default="")
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    item = relationship("TestItem")
    source = relationship("EvidenceSource")


class TestRecord(Base):
    __tablename__ = "test_records"

    id = Column(String, primary_key=True, default=uuid_str)
    student_id = Column(String, ForeignKey("students.id"))
    template_id = Column(String, ForeignKey("test_templates.id"))
    test_date = Column(Date, nullable=True)
    total_score = Column(Float, default=0)
    overall_level = Column(String(30), default="")
    standard_version = Column(String(30), default="V1.0")

    auto_conclusion = Column(Text, default="")
    manual_conclusion = Column(Text, default="")
    auto_advice = Column(Text, default="")
    manual_advice = Column(Text, default="")
    review_notes = Column(Text, default="")
    reviewer = Column(String(100), default="")
    report_status = Column(String(20), default="待审核")  # 待审核/需修改/已确认

    created_at = Column(DateTime, server_default=func.now())

    student = relationship("Student")
    template = relationship("TestTemplate")
    results = relationship("TestResult", back_populates="record", cascade="all, delete-orphan")


class TestResult(Base):
    __tablename__ = "test_results"

    id = Column(String, primary_key=True, default=uuid_str)
    record_id = Column(String, ForeignKey("test_records.id"))
    test_item_id = Column(String, ForeignKey("test_items.id"))
    raw_value = Column(Float, nullable=True)
    unit = Column(String(20), default="")
    reference_standard_id = Column(String, ForeignKey("reference_standards.id"), nullable=True)
    score = Column(Float, default=0)
    level = Column(String(30), default="")
    interpretation = Column(Text, default="")

    record = relationship("TestRecord", back_populates="results")
    item = relationship("TestItem")
    reference = relationship("ReferenceStandard")


class TrainingAdviceRule(Base):
    __tablename__ = "training_advice_rules"

    id = Column(String, primary_key=True, default=uuid_str)
    sport_type = Column(String(50), default="通用")
    population_type = Column(String(20), default="通用")
    gender = Column(String(20), default="通用")
    age_min = Column(Integer, default=7)
    age_max = Column(Integer, default=65)
    dimension = Column(String(50), nullable=False)
    score_min = Column(Float, default=0)
    score_max = Column(Float, default=100)
    injury_condition = Column(Text, default="")
    advice_text = Column(Text, nullable=False)
    risk_warning = Column(Text, default="")
    priority = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
