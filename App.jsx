
import React, { useEffect, useMemo, useState } from "react";
import { Activity, FileText, CheckCircle, Edit3, Plus, RefreshCw } from "lucide-react";
import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer, Tooltip } from "recharts";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

function Badge({ children, type = "default" }) {
  return <span className={`badge ${type}`}>{children}</span>;
}

function App() {
  const [students, setStudents] = useState([]);
  const [templates, setTemplates] = useState([]);
  const [template, setTemplate] = useState(null);
  const [selectedStudentId, setSelectedStudentId] = useState("");
  const [selectedTemplateId, setSelectedTemplateId] = useState("basket-youth");
  const [values, setValues] = useState({
    sprint30: 4.82,
    tRun: 11.3,
    "505": 3.08,
    verticalJump: 42,
    broadJump: 190,
    plank: 80,
    sitReach: 5,
    yoyo: 960,
  });
  const [report, setReport] = useState(null);
  const [tab, setTab] = useState("input");
  const [review, setReview] = useState({
    manual_conclusion: "",
    manual_advice: "",
    review_notes: "请人工核对测试数据、参考值匹配、伤病风险提示和训练建议后再确认报告。",
    reviewer: "主教练",
    report_status: "待审核",
  });
  const [newStudent, setNewStudent] = useState({
    name: "张三",
    gender: "男",
    age: 14,
    height_cm: 168,
    weight_kg: 58,
    sport_type: "篮球",
    training_level: "普通",
    injury_history: "无明显伤病",
  });

  async function loadBase() {
    const [s, t] = await Promise.all([
      fetch(`${API}/students`).then((r) => r.json()),
      fetch(`${API}/templates`).then((r) => r.json()),
    ]);
    setStudents(s);
    setTemplates(t);
    if (!selectedStudentId && s[0]) setSelectedStudentId(s[0].id);
  }

  async function loadTemplate(id) {
    const detail = await fetch(`${API}/templates/${id}`).then((r) => r.json());
    setTemplate(detail);
  }

  useEffect(() => {
    loadBase();
  }, []);

  useEffect(() => {
    if (selectedTemplateId) loadTemplate(selectedTemplateId);
  }, [selectedTemplateId]);

  const selectedStudent = students.find((s) => s.id === selectedStudentId);

  const radarData = useMemo(() => {
    if (!report) return [];
    const groups = {};
    report.results.forEach((r) => {
      if (!groups[r.dimension]) groups[r.dimension] = [];
      groups[r.dimension].push(r.score);
    });
    return Object.entries(groups).map(([dimension, scores]) => ({
      dimension,
      score: Math.round(scores.reduce((a, b) => a + b, 0) / scores.length),
    }));
  }, [report]);

  async function createStudent() {
    const created = await fetch(`${API}/students`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...newStudent, age: Number(newStudent.age), height_cm: Number(newStudent.height_cm), weight_kg: Number(newStudent.weight_kg) }),
    }).then((r) => r.json());
    await loadBase();
    setSelectedStudentId(created.id);
  }

  async function generateReport() {
    if (!selectedStudentId || !selectedTemplateId) return;
    const payload = {
      student_id: selectedStudentId,
      template_id: selectedTemplateId,
      results: Object.fromEntries(Object.entries(values).map(([k, v]) => [k, Number(v)]).filter(([, v]) => Number.isFinite(v))),
    };
    const generated = await fetch(`${API}/reports/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then((r) => r.json());
    setReport(generated);
    setReview({
      manual_conclusion: generated.manual_conclusion || "",
      manual_advice: generated.manual_advice || "",
      review_notes: generated.review_notes || "",
      reviewer: generated.reviewer || "主教练",
      report_status: generated.report_status || "待审核",
    });
    setTab("report");
  }

  async function saveReview(status) {
    if (!report) return;
    const payload = { ...review, report_status: status || review.report_status };
    const updated = await fetch(`${API}/reports/${report.record_id}/review`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then((r) => r.json());
    setReport(updated);
    setReview(payload);
  }

  return (
    <div className="page">
      <header className="hero">
        <div className="brand">
          <div className="logo"><Activity size={28} /></div>
          <div>
            <h1>个体化体能评估与报告生成系统 V1</h1>
            <p>专项模板 · 参考值评分 · 报告初稿 · 人工审核确认</p>
          </div>
        </div>
        <div className="status">
          <Badge>{template?.template_name || "未选择模板"}</Badge>
          <Badge type={report?.report_status === "已确认" ? "ok" : "warn"}>报告状态：{report?.report_status || "未生成"}</Badge>
        </div>
      </header>

      <nav className="tabs">
        <button className={tab === "input" ? "active" : ""} onClick={() => setTab("input")}>学员与录入</button>
        <button className={tab === "report" ? "active" : ""} onClick={() => setTab("report")}>报告预览</button>
        <button className={tab === "review" ? "active" : ""} onClick={() => setTab("review")}>人工审核</button>
        <button className={tab === "templates" ? "active" : ""} onClick={() => setTab("templates")}>模板说明</button>
      </nav>

      {tab === "input" && (
        <main className="grid two">
          <section className="card">
            <h2>学员档案</h2>
            <div className="field">
              <label>选择已有学员</label>
              <select value={selectedStudentId} onChange={(e) => setSelectedStudentId(e.target.value)}>
                {students.map((s) => <option key={s.id} value={s.id}>{s.name} / {s.gender} / {s.age}岁 / {s.sport_type}</option>)}
              </select>
            </div>
            <div className="subgrid">
              {Object.entries(newStudent).map(([k, v]) => (
                <div className="field" key={k}>
                  <label>{k}</label>
                  <input value={v} onChange={(e) => setNewStudent((p) => ({ ...p, [k]: e.target.value }))} />
                </div>
              ))}
            </div>
            <button className="primary" onClick={createStudent}><Plus size={16} /> 新增学员</button>

            {selectedStudent && (
              <div className="summary">
                <p><b>当前学员：</b>{selectedStudent.name}</p>
                <p>{selectedStudent.gender} / {selectedStudent.age}岁 / {selectedStudent.population_type} / BMI {selectedStudent.bmi || "-"}</p>
                <p><b>伤病备注：</b>{selectedStudent.injury_history || "无"}</p>
              </div>
            )}
          </section>

          <section className="card">
            <h2>测试录入</h2>
            <div className="field">
              <label>选择测试模板</label>
              <select value={selectedTemplateId} onChange={(e) => setSelectedTemplateId(e.target.value)}>
                {templates.map((t) => <option key={t.id} value={t.id}>{t.template_name} / {t.population_type} / {t.version}</option>)}
              </select>
            </div>

            <table>
              <thead>
                <tr><th>项目</th><th>维度</th><th>成绩</th><th>单位</th></tr>
              </thead>
              <tbody>
                {template?.items?.map((item) => (
                  <tr key={item.id}>
                    <td><b>{item.item_name}</b><small>{item.test_protocol}</small></td>
                    <td>{item.dimension}</td>
                    <td><input type="number" value={values[item.id] ?? ""} onChange={(e) => setValues((p) => ({ ...p, [item.id]: e.target.value }))} /></td>
                    <td>{item.unit}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <button className="primary" onClick={generateReport}><FileText size={16} /> 生成报告初稿</button>
          </section>
        </main>
      )}

      {tab === "report" && (
        <main className="grid two">
          {!report ? (
            <section className="card"><h2>尚未生成报告</h2><p>请先在“学员与录入”中生成报告初稿。</p></section>
          ) : (
            <>
              <section className="card">
                <h2>报告总览</h2>
                <div className="score">{report.total_score}<span>分</span></div>
                <p><b>整体等级：</b>{report.overall_level}</p>
                <p><b>学员：</b>{selectedStudent?.name}</p>
                <p><b>模板：</b>{template?.template_name}</p>
                <p><b>状态：</b><Badge type={report.report_status === "已确认" ? "ok" : "warn"}>{report.report_status}</Badge></p>
              </section>

              <section className="card">
                <h2>能力雷达图</h2>
                <div style={{ height: 320 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={radarData}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="dimension" />
                      <PolarRadiusAxis domain={[0, 100]} />
                      <Radar dataKey="score" fillOpacity={0.3} />
                      <Tooltip />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </section>

              <section className="card wide">
                <h2>综合评价</h2>
                <div className="reportText">{report.manual_conclusion || report.auto_conclusion}</div>
                <h2>训练建议</h2>
                <div className="reportText">{report.manual_advice || report.auto_advice}</div>
              </section>

              <section className="card wide">
                <h2>参考值对照表</h2>
                <table>
                  <thead><tr><th>维度</th><th>项目</th><th>成绩</th><th>参考值</th><th>等级</th><th>解释</th></tr></thead>
                  <tbody>
                    {report.results.map((r) => (
                      <tr key={r.test_item_id}>
                        <td>{r.dimension}</td>
                        <td>{r.item_name}</td>
                        <td>{r.raw_value}{r.unit}</td>
                        <td>{r.reference_text}</td>
                        <td>{r.level}</td>
                        <td>{r.interpretation}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </section>
            </>
          )}
        </main>
      )}

      {tab === "review" && (
        <main className="grid two">
          <section className="card">
            <h2>人工审核</h2>
            {!report ? <p>请先生成报告。</p> : (
              <>
                <div className="field"><label>审核人</label><input value={review.reviewer} onChange={(e) => setReview((p) => ({ ...p, reviewer: e.target.value }))} /></div>
                <div className="field"><label>报告状态</label><select value={review.report_status} onChange={(e) => setReview((p) => ({ ...p, report_status: e.target.value }))}><option>待审核</option><option>需修改</option><option>已确认</option></select></div>
                <button onClick={() => saveReview("需修改")} className="secondary"><Edit3 size={16} /> 保存为需修改</button>
                <button onClick={() => saveReview("已确认")} className="primary"><CheckCircle size={16} /> 确认报告</button>
              </>
            )}
          </section>

          <section className="card">
            <h2>人工修订内容</h2>
            <div className="field"><label>综合评价修订</label><textarea value={review.manual_conclusion} onChange={(e) => setReview((p) => ({ ...p, manual_conclusion: e.target.value }))} placeholder="为空则使用系统自动评价" /></div>
            <div className="field"><label>训练建议修订</label><textarea value={review.manual_advice} onChange={(e) => setReview((p) => ({ ...p, manual_advice: e.target.value }))} placeholder="填写后覆盖自动建议" /></div>
            <div className="field"><label>审核备注</label><textarea value={review.review_notes} onChange={(e) => setReview((p) => ({ ...p, review_notes: e.target.value }))} /></div>
          </section>

          <section className="card wide">
            <h2>复核清单</h2>
            <div className="checklist">
              {["学员年龄、性别、专项是否正确", "测试模板是否符合本次测试目的", "异常成绩是否为录入错误", "参考值是否匹配年龄/性别/专项", "伤病风险提示是否充分", "训练建议是否符合训练阶段", "报告措辞是否适合学员/家长", "确认后再导出或发送"].map((x) => <div key={x}>{x}</div>)}
            </div>
          </section>
        </main>
      )}

      {tab === "templates" && (
        <main className="card">
          <h2>第一版内置模板</h2>
          <div className="templateGrid">
            {templates.map((t) => (
              <div key={t.id} className="templateCard" onClick={() => { setSelectedTemplateId(t.id); setTab("input"); }}>
                <h3>{t.template_name}</h3>
                <p>{t.sport_type} · {t.population_type} · {t.age_min}-{t.age_max}岁</p>
                <Badge>{t.item_count}个测试项目</Badge>
              </div>
            ))}
          </div>
          <p className="note">V1 的模板和参考值用于流程验证；正式上线前必须将参考标准库替换为经审核的数据。</p>
        </main>
      )}
    </div>
  );
}

export default App;
