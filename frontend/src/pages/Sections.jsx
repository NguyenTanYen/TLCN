import { Fragment, useEffect, useMemo, useState } from 'react'
import { PageHelp } from '../components/Help'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { api, auth } from '../api'
import { ActionButton, Card, CourseSelect, Field, LecturerSelect, Loading, Modal, TableScroll } from '../components/ui'
import { useApi } from '../hooks'
import { SectionForm } from './Courses'
import ExcelImport from '../components/ExcelImport'

export default function Sections() {
  const { data, error, loading, reload } = useApi('/api/class-sections')
  const isAdmin = auth.user()?.role === 'admin'
  const [assignment, setAssignment] = useState(null)
  const [refresh, setRefresh] = useState(0)
  const [deleting, setDeleting] = useState(null)
  const [year, setYear] = useState('')
  const [sem, setSem] = useState('')
  const [q, setQ] = useState('')
  const [open, setOpen] = useState({})
  const years = useMemo(() => [...new Set((data || []).map(c => c.academic_year).filter(Boolean))].sort().reverse(), [data])
  const sems = useMemo(() => {
    const m = new Map()
    ;(data || []).filter(c => !year || c.academic_year === year).forEach(c => m.set(c.semester_id, c.semester))
    return [...m.entries()]
  }, [data, year])
  const groups = useMemo(() => {
    const k = q.trim().toLowerCase()
    const g = new Map()
    ;(data || []).forEach(c => {
      if (year && c.academic_year !== year) return
      if (sem && String(c.semester_id) !== sem) return
      if (k && !`${c.course_code} ${c.course_name} ${c.section_code} ${c.lecturer || ''}`.toLowerCase().includes(k)) return
      if (!g.has(c.course_id)) g.set(c.course_id, { id: c.course_id, code: c.course_code, name: c.course_name, rows: [] })
      g.get(c.course_id).rows.push(c)
    })
    return [...g.values()].sort((a, b) => a.code.localeCompare(b.code))
  }, [data, year, sem, q])
  const total = groups.reduce((s, g) => s + g.rows.length, 0)
  const isOpen = id => open[id] !== false
  const setAll = v => setOpen(Object.fromEntries(groups.map(g => [g.id, v])))
  return (
    <>
      <div className="page-h"><div><h1>Lớp học phần</h1><p className="muted">Các lớp học phần được nhóm theo môn học. Chọn lớp để tạo bài kiểm tra và xem kết quả chuẩn đầu ra.</p></div>
        {isAdmin && <div className="row gap wrap">
          <button type="button" className="btn primary" onClick={() => setAssignment('new')}>Nhập phân công</button>
          <ExcelImport scope="teaching" label="Nhập phân công Excel" onApplied={reload} />
          <ExcelImport scope="students" label="Nhập sinh viên Excel" onApplied={reload} />
          <button type="button" className="btn" onClick={() => setRefresh(n => n + 1)}>Làm mới từ Moodle</button>
        </div>}</div>
      {isAdmin && assignment !== null && <Assignment key={assignment} selected={assignment} select={setAssignment}
        sections={data || []} onClose={() => setAssignment(null)} onSaved={id => {
          setAssignment(null)
          setQ(''); setYear(''); setSem('')
          setOpen(prev => ({ ...prev, [id]: true }))
          reload(); setRefresh(n => n + 1)
        }} />}
      <PageHelp id="sections">{isAdmin && <p>Nhập phân công để tạo lớp hoặc đổi giảng viên cho một lớp. Nếu đã tạo khóa học bên Moodle, bấm Làm mới từ Moodle rồi chọn Đưa vào hệ thống để tránh tạo trùng.</p>}<p>Mỗi môn học có một bảng các lớp học phần của môn đó. Lọc theo năm học, học kỳ hoặc gõ mã/tên môn, mã lớp, giảng viên để tìm nhanh. Bấm vào lớp để tạo bài kiểm tra, xem điểm và kết quả chuẩn đầu ra của lớp.</p></PageHelp>
      <Loading error={error} loading={loading} />
      <MoodleCourses onImported={reload} refresh={refresh} />
      {data && data.length > 0 && <div className="toolbar section-filter">
        <input type="search" placeholder="Tìm môn, mã lớp, giảng viên…" value={q} onChange={e => setQ(e.target.value)} aria-label="Tìm lớp học phần" />
        <select value={year} onChange={e => { setYear(e.target.value); setSem('') }} aria-label="Lọc theo năm học"><option value="">Tất cả năm học</option>{years.map(y => <option key={y} value={y}>{y}</option>)}</select>
        <select value={sem} onChange={e => setSem(e.target.value)} aria-label="Lọc theo học kỳ"><option value="">Tất cả học kỳ</option>{sems.map(([id, name]) => <option key={id} value={id}>{name}</option>)}</select>
        <span className="grow" />
        <span className="muted small">{groups.length} môn · {total} lớp</span>
        <button className="btn sm ghost" onClick={() => setAll(true)}>Mở hết</button>
        <button className="btn sm ghost" onClick={() => setAll(false)}>Thu gọn</button>
      </div>}
      {groups.length > 0 && <Card><TableScroll label="Cuộn bảng lớp học phần"><table className="tbl banded">
        <thead><tr><th className="w-stt">STT</th><th>Mã lớp</th><th>Học kỳ</th><th className="name-cell">Giảng viên</th><th className="num-c">SV</th><th className="num-c">Bài KT</th><th className="c">Moodle</th><th className="c">Thao tác</th></tr></thead>
        <tbody>{groups.map(g => <Fragment key={g.id}>
          <tr className="band-sem"><td colSpan={8}><button type="button" className="band-btn" aria-expanded={isOpen(g.id)} onClick={() => setOpen({ ...open, [g.id]: !isOpen(g.id) })}>
            <span aria-hidden="true">{isOpen(g.id) ? '▾' : '▸'}</span> {g.name} <small>{g.code} · {g.rows.length} lớp</small></button></td></tr>
          {isOpen(g.id) && g.rows.map((cs, i) => <tr key={cs.id}>
            <td className="w-stt">{i + 1}</td><td className="nowrap"><Link to={`/sections/${cs.id}`}><b>{cs.section_code}</b></Link></td>
            <td className="c nowrap">{cs.semester}</td>
            <td>{cs.lecturer || <span className="muted">—</span>}</td>
            <td className="num-c">{cs.n_students}</td>
            <td className="num-c">{cs.n_exams}</td>
            <td className="c">{cs.moodle_course_id ? `#${cs.moodle_course_id}` : <span className="muted">—</span>}</td>
            <td><div className="row gap table-actions">
              <Link className="btn sm primary" to={`/sections/${cs.id}`}>Bài kiểm tra</Link>
              <Link className="btn sm" to={`/sections/${cs.id}/clo`}>Kết quả CĐR</Link>
              {isAdmin && <button type="button" className="btn sm danger" onClick={() => setDeleting(cs)}>Xóa lớp</button>}
            </div></td></tr>)}
        </Fragment>)}</tbody></table></TableScroll></Card>}
      {isAdmin && deleting && <Modal title="Xóa lớp học phần" size="sm" busy={deleting.busy} onClose={() => setDeleting(null)}>
        <p>Xóa lớp <b>{deleting.section_code}</b>{deleting.moodle_course_id ? ` và khóa học Moodle #${deleting.moodle_course_id} nếu còn` : ''}?</p>
        <p className="alert amber">Xóa vĩnh viễn {deleting.n_exams} bài kiểm tra, điểm, học liệu của lớp và danh sách {deleting.n_students} sinh viên. Không xóa tài khoản sinh viên. Không thể hoàn tác.</p>
        {deleting.error && <p className="alert red" role="alert">{deleting.error}</p>}
        <div className="row gap mt">
          <button className="btn" disabled={deleting.busy} onClick={() => setDeleting(null)}>Hủy</button>
          <button className="btn danger" disabled={deleting.busy} onClick={async () => {
            setDeleting({ ...deleting, busy: true })
            try {
              await api.del(`/api/class-sections/${deleting.id}?confirmed=true`)
              setDeleting(null)
              reload()
            } catch (err) { setDeleting({ ...deleting, busy: false, error: err.message }) }
          }}>{deleting.busy ? 'Đang xóa…' : 'Xác nhận xóa'}</button>
        </div>
      </Modal>}
      {data?.length === 0 && <div className="alert">Chưa có lớp học phần nào được phân công.</div>}
      {data?.length > 0 && !groups.length && <div className="alert amber">Không có lớp nào khớp bộ lọc.</div>}
    </>
  )
}

function Assignment({ selected, select, sections, onClose, onSaved }) {
  const existing = selected !== 'new'
  const section = sections.find(x => String(x.id) === selected)
  return <SectionForm s={section || {}} lecturerOnly={existing} onClose={onClose}
    assignment onSaved={onSaved} header={<>
      <div className="tabs">
        <button className={existing ? '' : 'on'} onClick={() => select('new')}>Tạo lớp mới</button>
        <button className={existing ? 'on' : ''} onClick={() => select('')}>Lớp có sẵn</button>
      </div>
      {existing && <Field label="Lớp học phần">
        <select value={selected} onChange={e => select(e.target.value)}>
          <option value="">{sections.length ? 'Chọn lớp học phần' : 'Chưa có lớp học phần'}</option>
          {sections.map(x => <option key={x.id} value={x.id}>{x.section_code} · {x.course_name} · {x.semester}</option>)}
        </select>
      </Field>}
      {section && <p className="muted small">Đang phụ trách · {section.lecturer || 'Chưa phân công'}</p>}
      {!existing && <p className="muted small">Nếu khóa học đã có trên Moodle, hãy chọn “Đưa vào hệ thống” ở danh sách khóa học Moodle.</p>}
    </>} />
}

export function MoodleCourses({ onImported, refresh = 0 }) {
  const isAdmin = auth.user()?.role === 'admin'
  const mc = useApi('/api/moodle/my-courses', [refresh])
  const [sp, setSp] = useSearchParams()
  const [dlg, setDlg] = useState(null)
  const focus = Number(sp.get('moodle')) || null
  const pending = (mc.data || []).filter(c => !c.section)
  useEffect(() => {
    if (focus && mc.data) { const c = mc.data.find(x => x.moodle_course_id === focus); if (c && !c.section) setDlg(c) }
  }, [focus, mc.data])
  if (mc.error) return <div className="alert amber">Không đọc được danh sách khóa học trên Moodle: {mc.error}
    {/Không có chức năng API/.test(mc.error) && ' – hệ thống đang chạy bản cũ: đóng cửa sổ hệ thống rồi chạy lại scripts/chay.bat.'}</div>
  if (refresh && mc.loading) return <p role="status">Đang kiểm tra khóa học Moodle…</p>
  if (!pending.length) return refresh ? <p className="muted small" role="status">Không có khóa học Moodle mới cần đưa vào hệ thống.</p> : null
  return <Card title={`Khóa học trên Moodle chưa có trong hệ thống (${pending.length})`} className="mb">
    <p className="muted small">{isAdmin ? 'Mọi khóa học trên Moodle chưa gắn lớp học phần.' : 'Các khóa học bạn là giảng viên trên Moodle nhưng chưa có lớp học phần tương ứng.'} Bấm "Đưa vào hệ thống" để tạo lớp học phần, gắn khóa học và lấy danh sách sinh viên đang ghi danh.</p>
    <table className="tbl compact"><thead><tr><th>Khóa học Moodle</th><th>Giảng viên</th><th className="num-c w-stt">SV</th><th className="act">Thao tác</th></tr></thead>
      <tbody>{pending.map(c => <tr key={c.moodle_course_id} className={c.moodle_course_id === focus ? 'hl' : ''}>
        <td><b>{c.shortname}</b> <small className="muted">#{c.moodle_course_id}</small><div className="small muted">{c.fullname}</div></td>
        <td className="small">{c.teachers.map(t => t.name).join(', ') || <span className="muted">chưa có</span>}</td>
        <td className="num-c">{c.n_students}</td>
        <td className="act"><button className="btn sm primary" onClick={() => setDlg(c)}>Đưa vào hệ thống</button></td></tr>)}</tbody></table>
    {dlg && <ImportForm c={dlg} isAdmin={isAdmin} onClose={() => { setDlg(null); if (focus) setSp({}) }}
      onDone={() => { setDlg(null); if (focus) setSp({}); mc.reload(); onImported() }} />}
  </Card>
}

function ImportForm({ c, isAdmin, onClose, onDone }) {
  const nav = useNavigate()
  const courses = useApi('/api/courses')
  const sems = useApi('/api/semesters').data
  const lecs = useApi(isAdmin ? '/api/lecturers' : null).data
  const s = c.suggest
  const [f, setF] = useState({ course_id: s.course_id || '', semester_id: s.semester_id || (s.new_semester ? 'new' : ''), section_code: s.section_code, lecturer_id: s.lecturer_id || '' })
  const [nw, setNw] = useState(null)
  const run = async () => {
    let course_id = Number(f.course_id)
    if (nw) course_id = (await api.post('/api/courses', { ...nw, credits: Number(nw.credits), clo_target_pct: 75 })).id
    const sem = f.semester_id === 'new' ? { semester_id: null, new_semester: { academic_year: s.new_semester.academic_year, term: s.new_semester.term } } : { semester_id: Number(f.semester_id) }
    const r = await api.post(`/api/moodle/courses/${c.moodle_course_id}/import`, { course_id, ...sem,
      section_code: f.section_code, lecturer_id: isAdmin ? Number(f.lecturer_id) : null })
    onDone(); nav(`/courses/${course_id}`)
    return r
  }
  const noCourse = !s.course_id && !f.course_id
  return <Modal title={`Đưa khóa học Moodle "${c.shortname}" vào hệ thống`} onClose={onClose}>
    <p className="muted small">{c.fullname} · {c.n_students} SV đang ghi danh sẽ được đưa vào danh sách lớp.</p>
    {!nw && <Field label="Môn học" hint={noCourse ? 'Không tìm thấy môn có mã trùng tên khóa học – chọn môn, hoặc ' + (isAdmin ? 'tạo môn mới.' : 'nhờ quản trị viên thêm môn học (menu Học phần → + Học phần mới).') : undefined}>
      <CourseSelect courses={courses.data} value={f.course_id} onChange={v => setF({ ...f, course_id: v })} /></Field>}
    {isAdmin && !nw && <button type="button" className="btn sm ghost" onClick={() => setNw({ course_code: (c.shortname || '').split(/[_\s-]/)[0], course_name: (c.fullname || '').split(' – ')[0], credits: 3 })}>+ Môn học mới</button>}
    {nw && <div className="row gap wrap">
      <Field label="Mã môn mới"><input value={nw.course_code} onChange={e => setNw({ ...nw, course_code: e.target.value })} /></Field>
      <Field label="Tên môn học"><input value={nw.course_name} onChange={e => setNw({ ...nw, course_name: e.target.value })} /></Field>
      <Field label="Tín chỉ"><input className="num" type="number" min="1" value={nw.credits} onChange={e => setNw({ ...nw, credits: e.target.value })} /></Field>
      <button type="button" className="btn sm ghost" onClick={() => setNw(null)}>Chọn môn có sẵn</button></div>}
    <div className="row gap">
      <Field label="Học kỳ"><select value={f.semester_id} onChange={e => setF({ ...f, semester_id: e.target.value })}>
        {s.new_semester && <option value="new">{s.new_semester.name} (tạo mới theo ngày bắt đầu khóa học)</option>}
        {sems?.map(x => <option key={x.id} value={x.id}>{x.name}</option>)}</select></Field>
      <Field label="Mã lớp học phần"><input value={f.section_code} onChange={e => setF({ ...f, section_code: e.target.value })} /></Field>
    </div>
    {isAdmin && <Field label="Giảng viên phụ trách"><LecturerSelect lecturers={lecs} value={f.lecturer_id} onChange={v => setF({ ...f, lecturer_id: v })} /></Field>}
    <div className="row"><span className="grow" />
      <ActionButton className="btn primary" disabled={(!nw && !f.course_id) || (nw && (nw.course_code.trim().length < 2 || nw.course_name.trim().length < 2)) || !f.semester_id || f.section_code.trim().length < 2 || (isAdmin && !f.lecturer_id)}
        okMsg={r => `Đã tạo lớp học phần, ${r.n_students} SV`} onRun={run}>Tạo lớp học phần</ActionButton></div>
  </Modal>
}
