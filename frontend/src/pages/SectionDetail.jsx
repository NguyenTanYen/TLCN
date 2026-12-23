import { useLayoutEffect, useRef, useState } from 'react'
import { PageHelp } from '../components/Help'
import { Link, Outlet, useLocation, useMatch, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { api, auth, coursesLabel, STATUS_VI } from '../api'
import { ActionButton, Badge, Card, Crumbs, FileButton, Loading, publicationStatus, useToast } from '../components/ui'
import { useApi } from '../hooks'
import { NewExamFlow, TYPE_VI } from '../components/NewExam'
import { SectionForm } from './Courses'
import SectionMaterials from '../components/SectionMaterials'
import ProcessGrades from '../components/ProcessGrades'
import GradeExports from '../components/GradeExports'
import { openMoodle, useMoodleBase } from '../moodle'

const ASSESS_VI = { process: 'Quá trình', final: 'Cuối kỳ' }

const nextStep = e => e.status === 'Analyzed' ? ['Xem kết quả', 'btn sm']
  : e.status === 'Draft' ? [{ unassigned: 'Chọn hình thức thi', online: 'Tạo Quiz trên Moodle', paper: 'In đề & chấm phiếu', manual: 'Nhập điểm' }[e.exam_type] || 'Mở', 'btn sm primary']
  : e.status === 'Synced' ? ['Mở kết quả', 'btn sm primary']
  : [{ online: 'Mở kết quả', paper: 'Chấm phiếu & phân tích', manual: 'Nhập điểm & phân tích' }[e.exam_type] || 'Mở', 'btn sm primary']

function IncomingQuiz({ quiz, section, onDone }) {
  const [kind, setKind] = useState('')
  const toast = useToast()
  const receive = async () => {
    const result = await api.post(`/api/class-sections/${section}/moodle-quizzes/${quiz.id}?kind=${kind}`)
    let message = 'Đã nhận đề từ Moodle.'
    let warning = false
    if (quiz.submitted && !result.missing_clo) {
      try {
        const r = await api.post(`/api/exams/${result.id}/sync?analyze=true`)
        message += ' Đã lấy ' + r.sync.n_attempts + ' bài làm.'
        if (r.warnings?.length) { warning = true; message += ' ' + r.warnings.join(' ') }
      } catch (err) {
        warning = true
        message += ' Chưa lấy được bài làm. Mở Kết quả để thử lại. ' + err.message
      }
    }
    if (result.missing_clo) message += ' Gắn CLO cho ' + result.missing_clo + ' câu trước khi lấy bài làm.'
    toast(message, warning ? 'red' : 'green')
    await onDone()
  }
  return <tr>
    <td className="section-exam-name"><strong>{quiz.name}</strong><div className="muted small">Moodle #{quiz.id} · Chưa tính CLO</div></td>
    <td className="num-c">{quiz.slots}</td>
    <td className="num-c">{quiz.submitted} đã nộp</td>
    <td><Badge tone="blue">Mới từ Moodle</Badge></td>
    <td className="act section-exam-action"><div className="row gap wrap">
      <select aria-label={'Loại đánh giá cho ' + quiz.name} value={kind} onChange={e => setKind(e.target.value)}>
        <option value="">Loại đánh giá</option><option value="process">Quá trình</option><option value="final">Cuối kỳ</option>
      </select>
      <ActionButton className="btn sm primary" disabled={!kind || !quiz.slots} onRun={receive}>{quiz.slots ? 'Nhận Quiz' : 'Đề trống'}</ActionButton>
    </div></td>
  </tr>
}

export default function SectionDetail() {
  const { id } = useParams()
  const secs = useApi('/api/class-sections')
  const cs = secs.data?.find(x => String(x.id) === id)
  const exams = useApi(`/api/class-sections/${id}/exams`)
  const students = useApi(`/api/class-sections/${id}/students`)
  const progs = useApi(`/api/class-sections/${id}/programs`)
  const [sp] = useSearchParams()
  const { key: locationKey, pathname } = useLocation()
  const profile = useMatch('/sections/:id/students/:sid')
  const examDetail = useMatch('/sections/:id/exams/:examId')
  const sectionUrl = `/sections/${id}`
  const child = profile ? 'students' : pathname.split('/')[3]
  const requested = sp.get('tab') === 'grade-exports' ? 'students' : sp.get('tab')
  const tab = child || (['materials', 'students', 'process-grades'].includes(requested) ? requested : 'exams')
  const tabs = useRef(null)
  const restored = useRef(null)
  const examOrigin = useRef(null)
  const [studentOrigin, setStudentOrigin] = useState(null)
  const [creating, setCreating] = useState(false)
  const [assigning, setAssigning] = useState(false)
  const [picked, setPicked] = useState([])
  const [prog, setProg] = useState('')
  const toast = useToast()
  const nav = useNavigate()
  const moodle = useMoodleBase()
  const isAdmin = auth.user()?.role === 'admin'
  const ex = exams.data || []
  const savedOrigin = studentOrigin?.sectionId === id ? studentOrigin : null
  const listOrigin = savedOrigin?.locationKey === locationKey ? savedOrigin : null
  const returningStudent = listOrigin?.studentId || sp.get('student')
  const grades = tab === 'process-grades'
  const showStudents = !child && tab === 'students'
  const showExams = !child && tab === 'exams'
  const pending = useApi(showExams && cs?.moodle_course_id ? `/api/class-sections/${id}/moodle-quizzes` : null)
  const linked = e => e.exam_type === 'online' && e.moodle_quiz_id && !e.moodle_pending_delete && !e.moodle_missing
  const quizCount = new Set(ex.filter(linked).map(e => e.moodle_quiz_id)).size
  const breakdown = [
    [quizCount, 'Quiz Moodle'],
    [ex.filter(e => e.exam_type === 'manual').length, 'nhập điểm'],
    [ex.filter(e => e.exam_type === 'paper').length, 'bài giấy'],
    [ex.filter(e => e.exam_type === 'online' && !linked(e)).length, 'trực tuyến chưa liên kết hoặc đã gỡ'],
    [ex.filter(e => !['online', 'manual', 'paper'].includes(e.exam_type)).length, 'chưa chọn hình thức'],
  ].filter(([n]) => n).map(([n, label]) => n + ' ' + label).join(' · ')
  const incoming = (pending.data || []).filter(q => !ex.some(e => e.moodle_quiz_id === q.id))
  const [checkedSection, setCheckedSection] = useState(null)
  const refreshQuizzes = () => Promise.all([pending.reload(), exams.reload()])

  useLayoutEffect(() => {
    if (!showExams || !exams.data || examOrigin.current?.sectionId !== id) return
    const origin = examOrigin.current
    const frame = requestAnimationFrame(() => {
      examOrigin.current = null
      const row = document.getElementById(`section-exam-${origin.examId}`)
      if (!row) return
      row.querySelector(origin.link)?.focus({ preventScroll: true })
      window.scrollBy({ top: row.getBoundingClientRect().top - origin.top, behavior: 'instant' })
    })
    return () => cancelAnimationFrame(frame)
  }, [id, showExams, exams.data])

  useLayoutEffect(() => {
    if (!child) return
    const frame = requestAnimationFrame(() => {
      const bar = tabs.current
      if (!bar) return
      const header = bar.closest('.section-header')
      if (header.getBoundingClientRect().top < 58 || bar.getBoundingClientRect().bottom > window.innerHeight * 0.65) {
        header.scrollIntoView({ block: 'start', behavior: 'instant' })
      }
    })
    return () => cancelAnimationFrame(frame)
  }, [child, pathname])

  useLayoutEffect(() => {
    if (!showStudents) {
      restored.current = null
      return
    }
    if (!students.data || secs.loading || progs.loading || restored.current === locationKey) return
    if (!returningStudent) return
    const row = document.getElementById(`section-student-${returningStudent}`)
    if (!row) return
    let frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => {
        restored.current = locationKey
        const link = row.querySelector(listOrigin?.action ? '.act a' : '.student-name')
        link?.focus({ preventScroll: true })
        if (listOrigin) {
          row.closest('.card-b').scrollLeft = listOrigin.left
          window.scrollBy({ top: row.getBoundingClientRect().top - listOrigin.top, behavior: 'instant' })
        } else {
          row.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' })
        }
      })
    })
    return () => cancelAnimationFrame(frame)
  }, [showStudents, students.data, secs.loading, progs.loading, locationKey, returningStudent, listOrigin])

  const rememberStudent = (event, row, studentId, action = false) => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    setStudentOrigin({ sectionId: id, locationKey, studentId: String(studentId), top: row.getBoundingClientRect().top, left: row.closest('.card-b').scrollLeft, action })
  }

  const rememberExam = (event, examId, link) => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    examOrigin.current = { sectionId: id, examId, link, top: event.currentTarget.closest('tr').getBoundingClientRect().top }
  }

  const importStudents = async file => {
    try { const r = await api.upload(`/api/class-sections/${id}/students/import`, file); toast(`Đã thêm ${r.added} SV vào lớp`); students.reload() }
    catch (e) { toast(e.message, 'red') }
  }

  const assign = async ids => {
    const r = await api.put(`/api/class-sections/${id}/students/program`, { program_id: prog ? Number(prog) : null, student_ids: ids })
    setPicked([]); students.reload(); return r
  }
  const several = (progs.data?.length ?? 0) > 1
  const st = students.data || []
  const unassigned = st.filter(s => !s.program_id).length
  const toggle = sid => setPicked(p => p.includes(sid) ? p.filter(x => x !== sid) : [...p, sid])

  const formatLabel = e => {
    if (linked(e)) return `Quiz Moodle #${e.moodle_quiz_id}`
    if (e.moodle_offlinequiz_id) return `Offline Quiz #${e.moodle_offlinequiz_id}`
    if (e.exam_type === 'manual') return 'Nhập điểm · Không tạo Quiz'
    if (e.exam_type === 'paper' && e.status !== 'Draft') return 'Đề giấy · Chấm trên hệ thống'
    if (e.exam_type === 'online' && !e.moodle_quiz_id) return 'Trực tuyến · Chưa tạo Quiz'
    return TYPE_VI[e.exam_type]
  }

  return (
    <>
      <Crumbs items={[['/courses', coursesLabel()], cs && [`/courses/${cs.course_id}`, `${cs.course_code} – ${cs.course_name}`], cs && [null, cs.section_code]]} />
      <header className={`section-header${examDetail ? ' is-exam-detail' : ''}`}>
        {!examDetail && <div className="section-header-main">
          <div>
            <h1>{cs ? `Lớp ${cs.section_code}` : 'Lớp học phần'}</h1>
            {cs && <ul className="section-meta muted">
              <li>{cs.course_name}</li><li>{cs.semester}</li><li>GV {cs.lecturer}</li><li>{cs.n_students} sinh viên</li>
            </ul>}
          </div>
          <div className="section-header-actions">
            {isAdmin && cs && <button className="btn" onClick={() => setAssigning(true)}>Đổi giảng viên</button>}
            <Link className="btn" to={`${sectionUrl}/stats${profile && sp.get('exam') ? `?exam=${sp.get('exam')}` : ''}`}>Thống kê lớp</Link>
            {!isAdmin && <button className="btn primary" onClick={() => setCreating(true)} disabled={!cs}>+ Tạo bài kiểm tra</button>}
          </div>
          {cs && <div className="section-moodle">
            {cs.moodle_course_id ? <>
              <a href={moodle && `${moodle}/course/view.php?id=${cs.moodle_course_id}`} onClick={e => { e.preventDefault(); openMoodle(`/course/view.php?id=${cs.moodle_course_id}`) }}>Khóa học Moodle #{cs.moodle_course_id} ↗</a>
              <ActionButton className="btn sm" title="Ghi danh lên Moodle các GV/SV còn thiếu (sau khi thêm SV vào lớp)" okMsg={r => `Đã đồng bộ lên Moodle: ${r.n_students} SV, ${r.enrolled} lượt ghi danh mới`}
                onRun={async () => { const r = await api.post(`/api/class-sections/${id}/moodle-provision`); secs.reload(); return r }}>Ghi danh GV/SV lên Moodle</ActionButton>
            </> : <>
              <ActionButton className="btn sm" title="Tạo khóa học mang mã lớp trên Moodle và ghi danh giảng viên + sinh viên của lớp" okMsg={r => `Đã tạo khóa học Moodle #${r.moodle_course_id}, ghi danh ${r.n_students} SV`}
                onRun={async () => { const r = await api.post(`/api/class-sections/${id}/moodle-provision`); secs.reload(); return r }}>Tạo khóa học trên Moodle</ActionButton>
              <ActionButton className="btn sm" title="Tìm khóa học Moodle có tên rút gọn hoặc mã khóa học trùng mã lớp" okMsg={r => `Đã gắn với khóa học Moodle #${r.moodle_course_id}`}
                onRun={async () => { const r = await api.post(`/api/class-sections/${id}/moodle-autolink`); secs.reload(); return r }}>Gắn Moodle theo mã lớp</ActionButton>
            </>}
          </div>}
        </div>}
        <nav className="tabs section-tabs" aria-label="Các mục của lớp học phần" ref={tabs}>
          {[
            ['exams', sectionUrl, `Bài kiểm tra (${ex.length})`],
            ['students', `${sectionUrl}?tab=students`, `Sinh viên & điểm (${st.length})`],
            ['materials', `${sectionUrl}?tab=materials`, 'Học liệu & ôn tập'],
            ['clo', `${sectionUrl}/clo`, 'Chuẩn đầu ra'],
          ].map(([name, to, label]) => <Link key={name} to={to} aria-current={(grades ? 'students' : tab === 'remedial' ? 'materials' : tab) === name ? 'page' : undefined}>{label}</Link>)}
        </nav>
      </header>
      {showExams && <PageHelp id="section"><p>Mở một bài kiểm tra để phát hành hoặc xử lý bài làm. Trong <b>Kết quả</b> của bài, giảng viên có thể phân tích và công bố điểm.</p></PageHelp>}
      {['materials', 'remedial'].includes(tab) && <div className="class-tools">
        <nav aria-label="Học liệu và ôn tập">
          <Link to={sectionUrl + '?tab=materials'} aria-current={tab === 'materials' ? 'page' : undefined}>Tài liệu học tập</Link>
          <Link to={sectionUrl + '/remedial'} aria-current={tab === 'remedial' ? 'page' : undefined}>Câu sai và bài ôn tập</Link>
        </nav>
      </div>}
      <Outlet context={{ section: cs, exams: ex, studentOrigin: savedOrigin, reloadExams: exams.reload }} />
      {showStudents && <GradeExports key={id} sectionId={id} />}
      {tab === 'process-grades' && <ProcessGrades key={id} sectionId={id} readOnly={isAdmin} />}
      {showExams && <Card title={breakdown ? <>Danh sách bài kiểm tra <span className="exam-breakdown">{breakdown}</span></> : 'Danh sách bài kiểm tra'} actions={cs?.moodle_course_id && <ActionButton className="btn sm" disabled={pending.loading} onRun={async () => { await refreshQuizzes(); setCheckedSection(id) }}>Tìm Quiz mới từ Moodle</ActionButton>}>
        {checkedSection === id && !pending.loading && !pending.error && !exams.loading && !exams.error && !incoming.length &&
          <div className="muted small" role="status">Không có Quiz mới để nhận từ Moodle.</div>}
        {pending.error && <p className="alert amber">Chưa kiểm tra được Quiz mới. {pending.error}</p>}
        {incoming.length > 0 && <p className="muted small">Có {incoming.length} Quiz mới. Chọn Quá trình hoặc Cuối kỳ rồi bấm Nhận Quiz. Bài đã nộp được lấy khi nhận đề có đủ CLO.</p>}
        <Loading error={exams.error} loading={exams.loading && !exams.data} />
        {exams.data && !ex.length && !incoming.length ? <div className="empty"><p>Lớp chưa có bài kiểm tra.</p></div>
        : <table className="tbl section-exams" aria-label="Danh sách bài kiểm tra">
          <thead><tr><th>Bài kiểm tra</th><th className="num-c">Số câu</th><th className="num-c">Bài làm</th><th>Trạng thái</th><th className="act">Thao tác</th></tr></thead>
          <tbody>{incoming.map(q => <IncomingQuiz key={'quiz-' + q.id} quiz={q} section={id} onDone={refreshQuizzes} />)}
          {ex.map(e => { const [label, cls] = nextStep(e)
            const [publishLabel, publishTone] = publicationStatus(e)
            const to = `${sectionUrl}/exams/${e.id}`
            return <tr key={e.id} id={`section-exam-${e.id}`}>
              <td className="section-exam-name"><Link className="section-exam-title" to={`${to}?step=exam`}
                onClick={event => rememberExam(event, e.id, '.section-exam-title')}>{e.exam_title}</Link>
                <div className="section-exam-meta muted small"><span>{formatLabel(e)}</span><span>{ASSESS_VI[e.assessment_type]}</span>{e.exam_date && <span>{e.exam_date}</span>}</div>
                {e.source_exam_id && <div className="muted small">{e.target_students ? 'Thi bù cho bài' : 'Giao từ đề'} #{e.source_exam_id}</div>}</td>
              <td className="num-c section-exam-count">{e.questions.length}<span className="section-exam-mobile-label"> câu</span></td>
              <td className="num-c section-exam-attempts">{e.n_attempts} dự thi · {e.n_absent} vắng</td>
              <td className="section-exam-state"><div className="section-exam-badges"><Badge tone={e.status === 'Analyzed' ? 'green' : e.status === 'Draft' ? 'gray' : 'blue'}>{STATUS_VI[e.status]}</Badge>
                {e.moodle_missing && <span title="Quiz đã xóa hoặc đang chờ xóa trên Moodle. Chọn Xóa bài để kiểm tra và xác nhận xóa dữ liệu trên hệ thống."><Badge tone="red">{e.moodle_pending_delete ? 'Moodle đang chờ xóa Quiz' : 'Quiz đã bị xóa trên Moodle'}</Badge></span>}
                {(e.publish_flag || e.moodle_results_state === 'failed') && <Badge tone={publishTone}>{!e.moodle_quiz_id && e.publish_flag && e.moodle_results_state === 'synced' ? 'Đã công bố điểm trên Moodle' : publishLabel}</Badge>}
                {e.moodle_quiz_id && e.questions.some(q => !q.clos) && <Link className="btn sm" to={`/questions?course=${e.course_id}`}>Cần gắn CLO</Link>}
                {!e.counts_for_clo && <Badge>Không tính CLO</Badge>}
                {e.timing_alerts?.n_warning > 0 && <Link className="section-exam-timing" to={`${to}?step=results&view=timing`}
                  onClick={event => rememberExam(event, e.id, '.section-exam-timing')}><Badge tone="red">{e.timing_alerts.n_warning} cảnh báo thời gian</Badge></Link>}</div></td>
              <td className="act section-exam-action"><Link className={cls} to={to}
                onClick={event => rememberExam(event, e.id, '.section-exam-action a')}>{label}</Link>
                {<Link className="btn sm danger" style={{ marginLeft: 6 }}
                  to={`${to}?action=delete`} aria-label={`Xóa bài ${e.exam_title}`}>Xóa bài</Link>}</td>
            </tr> })}
          </tbody>
        </table>}
      </Card>}
      {showStudents && <Card title="Danh sách sinh viên" actions={<>
        {cs?.moodle_course_id && <ActionButton className="btn sm" title="Bổ sung sinh viên từ khóa học Moodle đã liên kết"
          okMsg={r => `Đã thêm ${r.added} sinh viên từ Moodle · Lớp có ${r.n_students} sinh viên`}
          onRun={async () => {
            const result = await api.post(`/api/class-sections/${id}/moodle-roster`)
            await Promise.all([students.reload(), secs.reload()])
            return result
          }}>Lấy sinh viên từ Moodle</ActionButton>}
        <ActionButton className="btn sm" onRun={() => api.download('/api/students/template.xlsx', 'Mau_danh_sach_sinh_vien.xlsx')}>Tải tệp mẫu</ActionButton>
        <FileButton className="btn sm" accept=".xlsx,.csv" label="Nhập danh sách (Excel hoặc CSV)" onPick={importStudents} /></>}>
        <Loading {...students} />
        {several && <div className="student-program-filter">
          <label className="small">Chương trình đào tạo{' '}
            <select value={prog} onChange={e => setProg(e.target.value)}>
              <option value="">Chưa gán chương trình</option>
              {progs.data.map(p => <option key={p.id} value={p.id}>{p.code}{p.cohort_year ? ` · khóa ${p.cohort_year}` : ''}</option>)}
            </select></label>
          <ActionButton className="btn sm" disabled={!picked.length} okMsg={r => `Đã gán cho ${r.updated} SV`} onRun={() => assign(picked)}>Gán cho {picked.length} SV đã chọn</ActionButton>
          <ActionButton className="btn sm ghost" confirm={`Gán cho cả ${st.length} SV của lớp?`} okMsg={r => `Đã gán cho ${r.updated} SV`} onRun={() => assign(null)}>Gán cho cả lớp</ActionButton>
          {unassigned > 0 && <p className="muted small">{unassigned} sinh viên chưa được gán chương trình. Cần gán để tính kết quả PI/PLO của học phần này.</p>}
        </div>}
        <table className="tbl" aria-label="Danh sách sinh viên">
          <thead><tr>{several && <th className="check-cell" aria-label="Chọn sinh viên" />}
            <th className="w-s nowrap">Mã sinh viên</th><th className="name-cell">Họ và tên</th><th className="w-s">Lớp</th>
            {several && <th className="w-s">CTĐT</th>}<th className="w-s num-c">ID Moodle</th>
            <th className="w-s c">Trạng thái</th><th className="act">Kết quả</th>
          </tr></thead>
          <tbody>{st.map(s => {
            const to = `${sectionUrl}/students/${s.id}`
            const state = { fromStudentList: true }
            const open = (event, action) => {
              event.stopPropagation()
              rememberStudent(event, event.currentTarget.closest('tr'), s.id, action)
            }
            return <tr key={s.id} id={`section-student-${s.id}`} className={`click${String(s.id) === returningStudent ? ' student-returned' : ''}`}
              onClick={event => { rememberStudent(event, event.currentTarget, s.id); nav(to, { state }) }}>
            {several && <td className="check-cell" onClick={e => e.stopPropagation()}><input type="checkbox" aria-label={`Chọn ${s.full_name}`} checked={picked.includes(s.id)} onChange={() => toggle(s.id)} /></td>}
            <td className="nowrap">{s.student_code}</td><td><Link className="student-name" to={to} state={state} onClick={event => open(event, false)}>{s.full_name}</Link></td>
            <td className="nowrap">{s.class_name || <span className="muted">—</span>}</td>
            {several && <td className="nowrap">{s.program_code || <span className="muted">Chưa gán</span>}</td>}
            <td className="num-c">{s.moodle_user_id ?? '—'}</td><td className="c nowrap"><Badge tone={s.status === 'active' ? 'green' : 'gray'}>{s.status === 'active' ? 'Đang học' : 'Đã rút'}</Badge></td>
            <td className="act"><Link className="btn sm" to={to} state={state} onClick={event => open(event, true)}>Xem kết quả</Link></td>
          </tr>})}
          {students.data && !st.length && <tr><td className="table-empty" colSpan={several ? 8 : 6}>Lớp chưa có sinh viên.</td></tr>}</tbody>
        </table>
      </Card>}
      {assigning && cs && <SectionForm s={cs} lecturerOnly onClose={() => setAssigning(false)}
        onSaved={() => { setAssigning(false); secs.reload() }} />}
      {tab === 'materials' && cs && <SectionMaterials cs={cs} canEdit={auth.user()?.role === 'lecturer'} />}
      {creating && cs && <NewExamFlow cs={cs} onClose={() => setCreating(false)} />}
    </>
  )
}
