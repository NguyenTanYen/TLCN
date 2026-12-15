import { useState } from 'react'
import { PageHelp } from '../components/Help'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { api, auth, coursesLabel, STATUS_VI } from '../api'
import { ActionButton, Badge, Card, Crumbs, FileButton, Flow, Loading, publicationStatus, useToast } from '../components/ui'
import { useApi } from '../hooks'
import { NewExamFlow, TYPE_VI } from '../components/NewExam'
import SectionMaterials from '../components/SectionMaterials'
import { openMoodle, useMoodleBase } from '../moodle'

const ASSESS_VI = { process: 'Quá trình', final: 'Cuối kỳ' }

const nextStep = e => e.status === 'Analyzed' ? ['Xem kết quả', 'btn sm']
  : e.status === 'Draft' ? [{ online: 'Tạo bài trắc nghiệm trên Moodle', paper: 'In đề & chấm phiếu', manual: 'Nhập điểm' }[e.exam_type] || 'Mở', 'btn sm primary']
  : e.status === 'Synced' ? ['Phân tích', 'btn sm primary']
  : [{ online: 'Đồng bộ & phân tích', paper: 'Chấm phiếu & phân tích', manual: 'Nhập điểm & phân tích' }[e.exam_type] || 'Mở', 'btn sm primary']

export default function SectionDetail() {
  const { id } = useParams()
  const secs = useApi('/api/class-sections')
  const cs = secs.data?.find(x => String(x.id) === id)
  const exams = useApi(`/api/class-sections/${id}/exams`)
  const students = useApi(`/api/class-sections/${id}/students`)
  const mats = useApi(`/api/class-sections/${id}/materials`)
  const progs = useApi(`/api/class-sections/${id}/programs`)
  const [sp, setSp] = useSearchParams()
  const currentTab = sp.get('tab')
  const tab = ['materials', 'students'].includes(currentTab) ? currentTab : 'exams'
  const setTab = next => setSp(next === 'exams' ? {} : { tab: next })
  const [creating, setCreating] = useState(false)
  const [picked, setPicked] = useState([])
  const [prog, setProg] = useState('')
  const toast = useToast()
  const nav = useNavigate()
  const moodle = useMoodleBase()
  const isAdmin = auth.user()?.role === 'admin'
  const ex = exams.data || []
  const analyzed = ex.filter(e => e.status === 'Analyzed').length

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

  return (
    <>
      <div className="page-h">
        <div><Crumbs items={[['/courses', coursesLabel()], cs && [`/courses/${cs.course_id}`, `${cs.course_code} – ${cs.course_name}`], [null, cs?.section_code]]} />
          <h1>Lớp {cs?.section_code}</h1>
          <p className="muted">{cs?.course_name} · {cs?.semester} · GV {cs?.lecturer} · {cs?.n_students} SV ·{' '}
            {cs?.moodle_course_id ? <><a href={moodle && `${moodle}/course/view.php?id=${cs.moodle_course_id}`} onClick={e => { e.preventDefault(); openMoodle(`/course/view.php?id=${cs.moodle_course_id}`) }}>Khóa học Moodle #{cs.moodle_course_id} ↗</a>{' '}
              <ActionButton className="btn sm ghost" title="Ghi danh lên Moodle các GV/SV còn thiếu (sau khi thêm SV vào lớp)" okMsg={r => `Đã đồng bộ lên Moodle: ${r.n_students} SV, ${r.enrolled} lượt ghi danh mới`}
                onRun={async () => { const r = await api.post(`/api/class-sections/${id}/moodle-provision`); secs.reload(); return r }}>Đồng bộ GV/SV lên Moodle</ActionButton></>
              : <><ActionButton className="btn sm primary" title="Tạo khóa học mang mã lớp trên Moodle và ghi danh giảng viên + sinh viên của lớp" okMsg={r => `Đã tạo khóa học Moodle #${r.moodle_course_id}, ghi danh ${r.n_students} SV`}
                onRun={async () => { const r = await api.post(`/api/class-sections/${id}/moodle-provision`); secs.reload(); return r }}>Tạo khóa học trên Moodle</ActionButton>{' '}<ActionButton className="btn sm" title="Tìm khóa học Moodle có tên rút gọn hoặc mã khóa học trùng mã lớp" okMsg={r => `Đã gắn với khóa học Moodle #${r.moodle_course_id}`}
                onRun={async () => { const r = await api.post(`/api/class-sections/${id}/moodle-autolink`); secs.reload(); return r }}>Gắn Moodle theo mã lớp</ActionButton></>}</p></div>
        <div className="row gap wrap"><Link className="btn" to={`/sections/${id}/stats`}>Thống kê lớp &amp; từng SV</Link>
          {!isAdmin && <button className="btn primary" onClick={() => setCreating(true)}>+ Tạo bài kiểm tra</button>}</div>
      </div>
      <PageHelp id="section"><p><b>Tạo bài kiểm tra</b> → <b>lấy bài làm và phân tích</b> → xem <b>kết quả chuẩn đầu ra của lớp</b> → <b>ôn tập</b> cho sinh viên còn yếu.</p>
      <p>Cột "Bước tiếp theo" cho biết việc nên làm với từng bài. <b>Học liệu</b> là tùy chọn để gợi ý trang cần đọc khi sinh viên làm sai.</p></PageHelp>
      <Flow steps={[
        !isAdmin && { label: 'Tạo bài kiểm tra', sub: 'Trực tuyến, trên giấy hoặc nhập điểm', done: ex.length > 0, onClick: () => setCreating(true) },
        { label: 'Lấy bài làm & phân tích', sub: ex.length ? `${analyzed}/${ex.length} bài đã phân tích` : 'Mở bài → Đồng bộ & phân tích', done: analyzed > 0, on: tab === 'exams', onClick: () => setTab('exams') },
        { label: 'Kết quả chuẩn đầu ra của lớp', sub: 'Tỷ lệ SV đạt từng CLO của lớp', done: analyzed > 0, to: `/sections/${id}/clo` },
        { label: 'Ôn tập', sub: 'Bài riêng cho SV làm sai', to: `/sections/${id}/remedial` },
      ]} />
      <div className="tabs">
        <button className={tab === 'materials' ? 'on' : ''} onClick={() => setTab('materials')}>Học liệu{mats.data?.length > 0 ? ` (${mats.data.length})` : ''}</button>
        <button className={tab === 'exams' ? 'on' : ''} onClick={() => setTab('exams')}>Bài kiểm tra ({exams.data?.length ?? 0})</button>
        <button className={tab === 'students' ? 'on' : ''} onClick={() => setTab('students')}>Danh sách SV ({students.data?.length ?? 0})</button>
      </div>
      {tab === 'exams' && <Card>
        <Loading {...exams} />
        {exams.data && !ex.length ? <div className="empty"><p>Lớp chưa có bài kiểm tra.</p>
          {!isAdmin && <button className="btn primary" onClick={() => setCreating(true)}>Tạo bài kiểm tra đầu tiên</button>}</div>
        : <table className="tbl section-exams">
          <thead><tr><th>Bài kiểm tra</th><th className="num-c">Số câu</th><th>Bài làm</th><th>Trạng thái</th><th className="exam-next-desktop">Bước tiếp theo</th></tr></thead>
          <tbody>{ex.map(e => { const [label, cls] = nextStep(e)
            const [publishLabel, publishTone] = publicationStatus(e)
            return <tr key={e.id}>
              <td><Link to={`/exams/${e.id}`}><b>{e.exam_title}</b></Link>
                <div className="muted small">#{e.id} · {TYPE_VI[e.exam_type]} · {ASSESS_VI[e.assessment_type]}{e.exam_date ? ` · ${e.exam_date}` : ''}{e.source_exam_id ? ` · giao từ đề #${e.source_exam_id}` : ''}</div>
                <div className="exam-next-mobile"><Link className={cls} to={`/exams/${e.id}`}>{label}</Link></div></td>
              <td className="num-c">{e.questions.length}</td><td>{e.n_attempts} dự thi · {e.n_absent} vắng</td>
              <td><Badge tone={e.status === 'Analyzed' ? 'green' : e.status === 'Draft' ? 'gray' : 'blue'}>{STATUS_VI[e.status]}</Badge>
                {e.moodle_missing && <span title="Quiz của bài này đã bị xóa trên Moodle: không đồng bộ được. Bài chưa có kết quả có thể xóa; bài đã có kết quả được giữ lại."><Badge tone="red">Quiz đã bị xóa trên Moodle</Badge></span>}
                {(e.publish_flag || e.moodle_results_state === 'failed') && <Badge tone={publishTone}>{publishLabel}</Badge>}
                {!e.counts_for_clo && <span title="Không gộp vào kết quả CLO của lớp"><Badge>Không tính vào kết quả</Badge></span>}
                {e.timing_alerts?.n_warning > 0 && <Link to={`/exams/${e.id}?tab=timing`} title="Lượt làm bài có dấu hiệu bất thường (thời gian làm bài)"><Badge tone="red">⚠ {e.timing_alerts.n_warning} cảnh báo</Badge></Link>}</td>
              <td className="exam-next-desktop"><Link className={cls} to={`/exams/${e.id}`}>{label}</Link></td>
            </tr> })}
          </tbody>
        </table>}
      </Card>}
      {tab === 'students' && <Card actions={<>
        <ActionButton className="btn sm ghost" onRun={() => api.download('/api/students/template.xlsx', 'Mau_danh_sach_sinh_vien.xlsx')}>Tải file mẫu</ActionButton>
        <FileButton className="btn sm" accept=".xlsx,.csv" label="Nhập danh sách (Excel hoặc CSV)" onPick={importStudents} /></>}>
        <Loading {...students} />
        {several && <div className="row gap wrap" style={{ marginBottom: 10 }}>
          <label className="small">CTĐT áp dụng cho sinh viên{' '}
            <select value={prog} onChange={e => setProg(e.target.value)}>
              <option value="">Chưa gán (tính cho mọi CTĐT)</option>
              {progs.data.map(p => <option key={p.id} value={p.id}>{p.code}{p.cohort_year ? ` · khóa ${p.cohort_year}` : ''}</option>)}
            </select></label>
          <ActionButton className="btn sm" disabled={!picked.length} okMsg={r => `Đã gán cho ${r.updated} SV`} onRun={() => assign(picked)}>Gán cho {picked.length} SV đã chọn</ActionButton>
          <ActionButton className="btn sm ghost" confirm={`Gán cho cả ${st.length} SV của lớp?`} okMsg={r => `Đã gán cho ${r.updated} SV`} onRun={() => assign(null)}>Gán cho cả lớp</ActionButton>
          <span className="muted small">{unassigned ? `${unassigned} SV chưa gán CTĐT nên được tính vào mọi CTĐT có kế hoạch đo môn này.` : 'Mọi SV đã có CTĐT: kết quả PI/PLO chỉ tính SV thuộc CTĐT đó.'}</span>
        </div>}
        <table className="tbl"><thead><tr>{several && <th />}<th>MSSV</th><th>Họ tên</th><th>Lớp</th>{several && <th>CTĐT</th>}<th>Moodle user</th><th>Trạng thái</th><th /></tr></thead>
          <tbody>{st.map(s => <tr key={s.id} className="click" onClick={() => nav(`/sections/${id}/students/${s.id}`)}>
            {several && <td onClick={e => e.stopPropagation()}><input type="checkbox" aria-label={`Chọn ${s.full_name}`} checked={picked.includes(s.id)} onChange={() => toggle(s.id)} /></td>}
            <td>{s.student_code}</td><td><b>{s.full_name}</b></td><td>{s.class_name}</td>
            {several && <td>{s.program_code || <span className="muted">Chưa gán</span>}</td>}
            <td>{s.moodle_user_id ?? '—'}</td><td>{s.status === 'active' ? 'Đang học' : 'Rút HP'}</td>
            <td><Link className="btn sm" to={`/sections/${id}/students/${s.id}`} onClick={e => e.stopPropagation()}>Xem kết quả</Link></td></tr>)}</tbody></table>
      </Card>}
      {tab === 'materials' && cs && <SectionMaterials cs={cs} canEdit={auth.user()?.role === 'lecturer'} />}
      {creating && cs && <NewExamFlow cs={cs} onClose={() => setCreating(false)} />}
    </>
  )
}
