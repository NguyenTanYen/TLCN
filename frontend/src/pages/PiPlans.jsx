import { useEffect, useState } from 'react'
import { PageHelp } from '../components/Help'
import { api, fmtPct } from '../api'
import { Achieved, ActionButton, Card, CourseSelect, Field, LecturerSelect, Loading, Modal } from '../components/ui'
import { useApi, useDefaultYear, useProgram } from '../hooks'
import { ProgramPicker } from '../components/ui'
import ExcelImport from '../components/ExcelImport'

export default function PiPlans() {
  const { sems, years, year, setYear, latestSemesterId } = useDefaultYear()
  const pg = useProgram()
  const plans = useApi(year && pg.pid ? `/api/pi-plans?academic_year=${year}&program_id=${pg.pid}` : null)
  const assigns = useApi(pg.pid ? `/api/assignments?program_id=${pg.pid}` : null)
  const [form, setForm] = useState(null)
  const [aForm, setAForm] = useState(false)
  return (
    <>
      <div className="page-h"><div><h1>Kế hoạch đo chỉ báo (PI) của chương trình</h1><p className="muted">Mỗi chỉ báo (PI) của chuẩn đầu ra chương trình được đo ở một môn học, trong một học kỳ, do một giảng viên phụ trách; kết quả lấy từ các CLO của môn đó.</p></div>
        <div className="row gap wrap"><ProgramPicker {...pg} /><Field label="Năm học"><select value={year || ''} onChange={e => setYear(e.target.value)}>{years.map(y => <option key={y}>{y}</option>)}</select></Field>
          <button className="btn primary" onClick={() => setForm({})}>+ Thêm kế hoạch</button></div></div>
      <PageHelp id="piplans"><p>Chỉ báo (PI) là tiêu chí nhỏ dùng để đo một chuẩn đầu ra chương trình. Ở đây Quản trị viên quyết định mỗi PI được đo ở <b>môn nào</b>, <b>học kỳ nào</b> và <b>giảng viên nào</b> chịu trách nhiệm. Kết quả hiện ở cột cuối sau khi các lớp có kết quả.</p></PageHelp>
      <Card title={`Kế hoạch năm học ${year}`} actions={<ActionButton className="btn sm" disabled={!pg.pid || !year}
        onRun={() => api.download(`/api/reports/programs/${pg.pid}/bm3.xlsx?academic_year=${year}&form=bm3b`, `BM3B_${year}.xlsx`)}>Xuất BM 3B</ActionButton>}>
        <Loading {...plans} />
        <table className="tbl"><thead><tr><th className="c">CĐR</th><th className="c">PI</th><th>Môn học lấy minh chứng</th><th>CLO minh chứng</th><th>Phương pháp</th><th className="nowrap">Chu kỳ</th><th className="nowrap">Thời gian</th><th>GV phụ trách</th><th className="c">Chỉ tiêu</th><th>Kết quả</th><th className="act">Thao tác</th></tr></thead>
          <tbody>{plans.data?.map(p => <tr key={p.id}><td className="c"><b>{p.plo_code}</b></td><td className="c nowrap" title={p.pi_description}>{p.pi_code}</td><td>{p.course_code} – {p.course_name}</td><td>{p.clo_codes || '—'}</td>
            <td>{p.method}</td><td className="nowrap">{p.cycle}</td><td className="nowrap">{p.semester}</td><td>{p.lecturer || '—'}</td><td className="c">{p.target_pct}%</td>
            <td>{p.n_evaluated ? <>{p.n_achieved}/{p.n_evaluated} = {fmtPct(p.achieved_pct)} <Achieved ok={!!p.is_achieved} /></> : <Achieved ok={null} />}</td>
            <td className="act"><button className="btn sm" onClick={() => setForm(p)}>Sửa</button> 
              <ActionButton className="btn sm ghost" okMsg="Đã xóa" title="Xóa kế hoạch" confirm={`Xóa kế hoạch đo ${p.pi_code} tại môn ${p.course_code}? Kết quả PI của kế hoạch này cũng bị xóa.`} onRun={async () => { await api.del(`/api/pi-plans/${p.id}`); plans.reload() }}>✕</ActionButton></td></tr>)}</tbody></table>
      </Card>
      <Card title="Phân công đánh giá PI theo học kỳ" actions={<><ExcelImport scope="assessment" className="btn sm" onApplied={assigns.reload} /> <button className="btn sm primary" onClick={() => setAForm(true)}>+ Phân công</button></>}>
        <div className="row gap wrap mb">{[...new Map((assigns.data || []).map(a => [a.semester_id, a.semester])).entries()].map(([sid, name]) =>
          <ActionButton key={sid} className="btn sm" onRun={() => api.download(`/api/reports/semesters/${sid}/assignments.xlsx?program_id=${pg.pid}`, `Phan_cong_danh_gia_PIs_${name}.xlsx`)}>⬇ Xuất bảng phân công {name} (.xlsx)</ActionButton>)}</div>
        <table className="tbl"><thead><tr><th>Học kỳ</th><th>Môn học</th><th>CTĐT có môn này</th><th>GV phụ trách</th><th>Ghi chú</th><th className="act">Thao tác</th></tr></thead>
          <tbody>{assigns.data?.map(a => <tr key={a.id}><td className="nowrap">{a.semester}</td><td>{a.course_code} – {a.course_name}</td>
            <td className="small">{a.programs || <span className="muted">—</span>}{a.programs?.includes(',') && <div className="muted">Môn dùng chung: một phân công cho mọi CTĐT</div>}</td>
            <td>{a.all_supervisors ? <span className="pill blue">{a.lecturer}</span> : a.lecturer}</td><td>{a.note}</td>
            <td className="act"><ActionButton className="btn sm ghost" okMsg="Đã xóa" title="Xóa phân công" confirm={`Xóa phân công ${a.course_code} – ${a.lecturer}?`}
              onRun={async () => { await api.del(`/api/assignments/${a.id}`); assigns.reload() }}>✕</ActionButton></td></tr>)}</tbody></table>
        <p className="muted small">Phân công theo môn và học kỳ, không theo CTĐT: kết quả đo của một môn được dùng cho mọi CTĐT có môn đó (PI/PLO của từng CTĐT chỉ tính sinh viên thuộc CTĐT ấy), nên môn nằm ở nhiều CTĐT chỉ cần một phân công. Bảng chỉ hiện môn thuộc CTĐT đang chọn ở trên. Môn tiểu luận chuyên ngành, khóa luận tốt nghiệp… không có GV phụ trách riêng: chọn "Tất cả thầy/cô có hướng dẫn".</p>
      </Card>
      {aForm && <AssignForm sems={sems || []} defSem={latestSemesterId} onClose={() => setAForm(false)} onSaved={() => { setAForm(false); assigns.reload() }} />}
      {form && <PlanForm plan={form} sems={sems || []} defSem={latestSemesterId} pid={pg.pid} onClose={() => setForm(null)} onSaved={() => { setForm(null); plans.reload() }} />}
    </>
  )
}

function AssignForm({ sems, defSem, onClose, onSaved }) {
  const courses = useApi('/api/courses').data?.filter(c => c.managing_unit === 'Khoa Công nghệ Thông tin')
  const lecturers = useApi('/api/lecturers').data
  const [f, setF] = useState({ semester_id: defSem || '', course_id: '', lecturer_id: '', all_supervisors: false, note: '' })
  return <Modal title="Phân công đánh giá PI" onClose={onClose}>
    <div className="row gap">
      <Field label="Học kỳ"><select value={f.semester_id} onChange={e => setF({ ...f, semester_id: e.target.value })}>{sems.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}</select></Field>
      <Field label="Môn học"><CourseSelect courses={courses} value={f.course_id} onChange={v => setF({ ...f, course_id: v })} /></Field>
    </div>
    <label className="row gap check"><input type="checkbox" checked={f.all_supervisors} onChange={e => setF({ ...f, all_supervisors: e.target.checked, lecturer_id: '' })} /> Tất cả thầy/cô có hướng dẫn (TLCN, KLTN…)</label>
    {!f.all_supervisors && <Field label="Giảng viên"><LecturerSelect lecturers={lecturers} value={f.lecturer_id} onChange={v => setF({ ...f, lecturer_id: v })} /></Field>}
    <Field label="Ghi chú"><input value={f.note} onChange={e => setF({ ...f, note: e.target.value })} placeholder="VD Đánh giá theo 7 CĐR" /></Field>
    <div className="row"><span className="grow" />
      <ActionButton className="btn primary" disabled={!f.semester_id || !f.course_id || (!f.all_supervisors && !f.lecturer_id)} okMsg="Đã lưu phân công"
        onRun={async () => { await api.post('/api/assignments', { semester_id: Number(f.semester_id), course_id: Number(f.course_id),
          lecturer_id: f.all_supervisors ? null : Number(f.lecturer_id), all_supervisors: f.all_supervisors, note: f.note }); onSaved() }}>Lưu</ActionButton></div>
  </Modal>
}

function PlanForm({ plan, sems, defSem, pid, onClose, onSaved }) {
  const prog = useApi(`/api/programs/${pid}`).data
  const courses = useApi('/api/courses').data?.filter(c => c.managing_unit === 'Khoa Công nghệ Thông tin')
  const lecturers = useApi('/api/lecturers').data
  const [f, setF] = useState({ pi_id: plan.pi_id || '', course_id: plan.course_id || '', semester_id: plan.semester_id || defSem || '', method: plan.method || 'Bài thi trắc nghiệm (Moodle/giấy)',
    cycle: plan.cycle || '2 năm/lần', target_pct: plan.target_pct ?? 75, lecturer_id: plan.lecturer_id || '', clo_ids: [] })
  const course = useApi(f.course_id ? `/api/courses/${f.course_id}` : null).data
  const [inited, setInited] = useState(false)
  useEffect(() => {
    if (!inited && course && String(course.id) === String(plan.course_id) && plan.clo_codes) {
      const codes = plan.clo_codes.split(','); setF(x => ({ ...x, clo_ids: course.clos.filter(c => codes.includes(c.clo_code)).map(c => c.id) })); setInited(true)
    }
  }, [course, inited, plan])
  const set = k => e => setF({ ...f, [k]: e.target.value })
  const pis = (prog?.plos || []).flatMap(p => p.pis.map(pi => ({ ...pi, plo_code: p.plo_code })))
  const save = async () => {
    const body = { ...f, pi_id: Number(f.pi_id), course_id: Number(f.course_id), semester_id: Number(f.semester_id), target_pct: Number(f.target_pct), lecturer_id: f.lecturer_id ? Number(f.lecturer_id) : null }
    plan.id ? await api.put(`/api/pi-plans/${plan.id}`, body) : await api.post('/api/pi-plans', body)
    onSaved()
  }
  return <Modal title={plan.id ? 'Sửa kế hoạch đo PI' : 'Thêm kế hoạch đo PI'} onClose={onClose}>
    <Field label="PI"><select value={f.pi_id} onChange={set('pi_id')}><option value="">— chọn —</option>
      {pis.map(pi => <option key={pi.id} value={pi.id}>{pi.plo_code} · {pi.pi_code}: {pi.description.slice(0, 70)}</option>)}</select></Field>
    <div className="grid2">
      <Field label="Môn học lấy minh chứng"><CourseSelect courses={courses} value={f.course_id} onChange={v => setF({ ...f, course_id: v, clo_ids: [] })} /></Field>
      <Field label="Học kỳ"><select value={f.semester_id} onChange={set('semester_id')}>{sems.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}</select></Field>
      <Field label="Phương pháp"><input value={f.method} onChange={set('method')} /></Field>
      <Field label="Chu kỳ"><input value={f.cycle} onChange={set('cycle')} /></Field>
      <Field label="Chỉ tiêu (%)"><input type="number" value={f.target_pct} onChange={set('target_pct')} /></Field>
      <Field label="GV phụ trách"><LecturerSelect lecturers={lecturers} allowEmpty placeholder="— không chọn —" value={f.lecturer_id} onChange={v => setF({ ...f, lecturer_id: v })} /></Field>
    </div>
    {course && <Field group label="CLO của môn dùng làm minh chứng" hint="Không chọn CLO nào = dùng các CLO của môn gắn với chính PI này (CLO → PI); nếu chưa có thì dùng mọi CLO có đóng góp cho CĐR của PI"><div className="row gap wrap">{course.clos.map(c => <label key={c.id} className="row gap check">
      <input type="checkbox" checked={f.clo_ids.includes(c.id)} onChange={e => setF({ ...f, clo_ids: e.target.checked ? [...f.clo_ids, c.id] : f.clo_ids.filter(x => x !== c.id) })} />{c.clo_code}</label>)}</div></Field>}
    <div className="row"><span className="grow" /><ActionButton className="btn primary" disabled={!f.pi_id || !f.course_id || !f.semester_id || !String(f.method).trim()} okMsg="Đã lưu kế hoạch" onRun={save}>Lưu</ActionButton></div>
  </Modal>
}
