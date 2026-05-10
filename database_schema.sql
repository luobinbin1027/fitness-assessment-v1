
-- 个体化体能评估与报告生成系统 V1 数据库结构摘要
-- 实际运行使用 SQLAlchemy 自动建表，此文件用于开发沟通和数据库评审。

CREATE TABLE students (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  gender TEXT NOT NULL,
  age INTEGER NOT NULL,
  population_type TEXT NOT NULL,
  height_cm REAL,
  weight_kg REAL,
  bmi REAL,
  sport_type TEXT,
  training_level TEXT,
  training_years REAL,
  injury_history TEXT,
  health_notes TEXT,
  maturity_status TEXT,
  created_at TIMESTAMP
);

CREATE TABLE test_items (
  id TEXT PRIMARY KEY,
  item_name TEXT NOT NULL,
  dimension TEXT NOT NULL,
  unit TEXT NOT NULL,
  direction TEXT NOT NULL,
  data_type TEXT,
  test_protocol TEXT,
  equipment TEXT,
  precautions TEXT,
  is_active BOOLEAN
);

CREATE TABLE test_templates (
  id TEXT PRIMARY KEY,
  template_name TEXT NOT NULL,
  sport_type TEXT NOT NULL,
  population_type TEXT NOT NULL,
  gender_applicable TEXT,
  age_min INTEGER,
  age_max INTEGER,
  training_level TEXT,
  version TEXT,
  description TEXT,
  is_active BOOLEAN,
  created_at TIMESTAMP
);

CREATE TABLE template_items (
  id TEXT PRIMARY KEY,
  template_id TEXT,
  test_item_id TEXT,
  required BOOLEAN,
  weight REAL,
  display_order INTEGER,
  report_visible BOOLEAN
);

CREATE TABLE evidence_sources (
  id TEXT PRIMARY KEY,
  source_name TEXT NOT NULL,
  source_type TEXT,
  source_level TEXT,
  year INTEGER,
  country_or_region TEXT,
  organization TEXT,
  doi TEXT,
  url TEXT,
  license_note TEXT,
  reliability_note TEXT,
  created_at TIMESTAMP
);

CREATE TABLE reference_standards (
  id TEXT PRIMARY KEY,
  test_item_id TEXT,
  source_id TEXT,
  sport_type TEXT,
  population_type TEXT,
  gender TEXT,
  age_min INTEGER,
  age_max INTEGER,
  maturity_status TEXT,
  training_level TEXT,
  value_min REAL,
  value_max REAL,
  score INTEGER,
  level TEXT,
  direction TEXT,
  sample_size INTEGER,
  sample_profile TEXT,
  test_protocol TEXT,
  confidence_score REAL,
  standard_version TEXT,
  status TEXT,
  reviewer TEXT,
  reviewed_at TIMESTAMP,
  created_at TIMESTAMP
);

CREATE TABLE test_records (
  id TEXT PRIMARY KEY,
  student_id TEXT,
  template_id TEXT,
  test_date DATE,
  total_score REAL,
  overall_level TEXT,
  standard_version TEXT,
  auto_conclusion TEXT,
  manual_conclusion TEXT,
  auto_advice TEXT,
  manual_advice TEXT,
  review_notes TEXT,
  reviewer TEXT,
  report_status TEXT,
  created_at TIMESTAMP
);

CREATE TABLE test_results (
  id TEXT PRIMARY KEY,
  record_id TEXT,
  test_item_id TEXT,
  raw_value REAL,
  unit TEXT,
  reference_standard_id TEXT,
  score REAL,
  level TEXT,
  interpretation TEXT
);

CREATE TABLE training_advice_rules (
  id TEXT PRIMARY KEY,
  sport_type TEXT,
  population_type TEXT,
  gender TEXT,
  age_min INTEGER,
  age_max INTEGER,
  dimension TEXT,
  score_min REAL,
  score_max REAL,
  injury_condition TEXT,
  advice_text TEXT,
  risk_warning TEXT,
  priority INTEGER,
  is_active BOOLEAN
);
