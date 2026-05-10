
# 个体化体能评估与报告生成系统 V1

这是第一版可运行工程骨架，包含：

- 学员档案管理
- 测试项目库
- 专项测试模板
- 年龄、性别、人群类型匹配
- 参考值与自动评分
- 报告自动生成
- 人工审核、人工修订、报告确认
- SQLite 本地数据库
- FastAPI 后端
- React 前端

> 注意：V1 内置参考值为演示/占位标准，正式商业使用前必须替换为你们审核后的标准库。系统已经预留来源、置信等级、标准版本、审核状态字段。

## 目录结构

```text
fitness_assessment_v1/
  backend/
    app/
      main.py
      database.py
      models.py
      schemas.py
      scoring.py
      seed.py
    requirements.txt
  frontend/
    package.json
    index.html
    src/
      App.jsx
      main.jsx
      styles.css
  docs/
    database_schema.sql
    reference_standard_template.csv
```

## 后端运行

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows 使用 .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

启动后访问：

```text
http://localhost:8000/docs
```

第一次启动会自动创建 SQLite 数据库并写入样例数据。

## 前端运行

```bash
cd frontend
npm install
npm run dev
```

默认访问：

```text
http://localhost:5173
```

## V1 工作流

```text
1. 新增/选择学员
2. 选择测试模板
3. 录入测试成绩
4. 系统自动匹配参考值并评分
5. 自动生成报告初稿
6. 教练人工修改综合评价/训练建议/审核备注
7. 报告状态改为已确认
8. 导出或发送正式报告
```

## 生产环境必须补齐

1. 替换演示参考值为正式标准库。
2. 建立标准库审核流程。
3. PDF 导出接口。
4. 用户权限：教练、主管、管理员。
5. 操作日志与报告版本锁定。
6. 数据备份与隐私合规。
