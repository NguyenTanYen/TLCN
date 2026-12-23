import MakeupBatch from '../components/MakeupBatch'
import { Fragment, useEffect, useRef, useState } from 'react'
import { Histogram, ItemScatter } from '../components/ChartKit'
import { Link, Navigate, useNavigate, useOutletContext, useParams, useSearchParams } from 'react-router-dom'
import { api, auth, coursesLabel, fmtNum, fmtPct } from '../api'
import { C } from '../charts'
import { Achieved, ActionButton, Badge, Card, Crumbs, Field, Flow, Loading, Modal, Stat, diClass, pClass, publicationStatus, useToast } from '../components/ui'
import { MakeupGrade, ManualGrades } from '../components/ManualExam'
import { RubricGrades } from '../components/Rubric'
import PaperSystem from '../components/PaperSystem'
import { useApi } from '../hooks'
import { MatrixTable } from '../components/Blueprint'
import Timing from '../components/Timing'
import { Explanation, GenerateAll } from '../components/Explanation'
import { openMoodle } from '../moodle'
import { PrintExam } from '../components/PdfPreview'
import ExamTemplate from '../components/ExamTemplate'
import ExamQuestions from '../components/ExamQuestions'
import { DEFAULT_QUIZ_SHUFFLE, DeployDialog, QuizShuffleFields, TYPE_VI } from '../components/NewExam'

const CLS_TONE = { 'Tốt': 'green', 'Chấp nhận được': 'blue', 'Quá dễ': 'amber', 'Quá khó': 'amber', 'Cần xem lại (DI thấp)': 'amber', 'Cần loại bỏ/kiểm tra đáp án': 'red' }

const isAdmin = () => auth.user()?.role === 'admin'

const REVIEW_MODES = [
  ['full', 'Đầy đủ: điểm, đáp án, lời giải'],
  ['result', 'Điểm và đúng/sai'],
  ['score', 'Chỉ điểm']]

function ReviewMode({ e, onDone }) {
  const [mode, setMode] = useState(e.review_mode || 'full')
  const [busy, setBusy] = useState(false)
  const [note, setNote] = useState('')
  useEffect(() => setMode(e.review_mode || 'full'), [e.review_mode])
  const change = async v => {
    const before = mode
    setMode(v); setBusy(true); setNote('')
    try {
      const r = await api.patch(`/api/exams/${e.id}/review-mode`, { review_mode: v })
      setNote(r.moodle_error ? `Đã lưu, chưa cập nhật được Moodle: ${r.moodle_error}` : r.quiz || r.moodle ? 'Đã cập nhật trên Moodle' : '')
      onDone()
    } catch { setMode(before); setNote('Không lưu được, thử lại') }
    setBusy(false)
  }
  const online = e.exam_type === 'online'
  return <label className="small review-mode"
    title={online ? 'Áp dụng cho phần xem lại của Quiz trên Moodle (lúc tạo Quiz và khi bạn đổi mức) và cho trang kết quả của sinh viên.' : 'Áp dụng cho trang kết quả của sinh viên trên Moodle. Đổi mức thì bài đã công bố được gửi lại Moodle.'}>
    SV xem lại sau khi làm xong
    <select value={mode} disabled={busy} onChange={ev => change(ev.target.value)}>
      {REVIEW_MODES.map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
    {note && <span className="muted">{note}</span>}</label>
}

const pad = n => String(n).padStart(2, '0')
const toLocal = t => {
  if (!t) return ''
  const d = new Date(t * 1000)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}
const toUnix = v => (v ? Math.floor(new Date(v).getTime() / 1000) : 0)

function QuizTimeFields({ open, close, setOpen, setClose, disabled }) {
  const bad = open && close && toUnix(close) <= toUnix(open)
  return <div className="row gap wrap quiz-time-fields">
    <Field label="Giờ mở Quiz" hint="Để trống để mở ngay."><input type="datetime-local" value={open} disabled={disabled} onChange={x => setOpen(x.target.value)} /></Field>
    <Field label="Giờ đóng Quiz" hint="Để trống nếu không đặt hạn nộp."><input type="datetime-local" value={close} disabled={disabled} onChange={x => setClose(x.target.value)} /></Field>
    {bad && <span role="alert" className="small err">Giờ đóng phải sau giờ mở.</span>}
  </div>
}

function QuizTimes({ e, onDone }) {
  const [open, setOpen] = useState(toLocal(e.quiz_timeopen))
  const [close, setClose] = useState(toLocal(e.quiz_timeclose))
  useEffect(() => { setOpen(toLocal(e.quiz_timeopen)); setClose(toLocal(e.quiz_timeclose)) }, [e.quiz_timeopen, e.quiz_timeclose])
  const bad = open && close && toUnix(close) <= toUnix(open)
  const same = toUnix(open) === (e.quiz_timeopen || 0) && toUnix(close) === (e.quiz_timeclose || 0)
  return <section className="quiz-release-panel quiz-linked-schedule">
    <h4>Lịch mở và đóng bài</h4>
    <QuizTimeFields open={open} close={close} setOpen={setOpen} setClose={setClose} />
    <div className="quiz-linked-row">
      <p className="small muted">Nếu cho xem đáp án, sinh viên xem được sau khi Quiz đóng.</p>
      <ActionButton className="btn" disabled={bad || same} okMsg={r => r.moodle_error ? `Đã lưu, chưa cập nhật được Moodle: ${r.moodle_error}` : 'Đã cập nhật giờ mở/đóng trên Moodle'}
        onRun={async () => { const r = await api.patch(`/api/exams/${e.id}/quiz-times`, { timeopen: toUnix(open), timeclose: toUnix(close) }); onDone(); return r }}>Lưu giờ mở/đóng</ActionButton>
    </div>
  </section>
}

export default function ExamDetail({ embedded = false }) {
  const { id, examId } = useParams()
  const selectedId = embedded ? examId : id
  return <ExamDetailContent key={selectedId} id={selectedId} sectionId={embedded ? id : null} />
}

function ExamDetailContent({ id, sectionId }) {
  const exam = useApi(`/api/exams/${id}`)
  const [sp, setSp] = useSearchParams()
  const nav = useNavigate()
  const sectionContext = useOutletContext()
  const [copy, setCopy] = useState(false)
  const [paperRevision, setPaperRevision] = useState(0)
  const toast = useToast()
  const [sending, setSending] = useState(false)
  const [deleteDialog, setDeleteDialog] = useState(() =>
    sp.get('action') === 'delete' ? { busy: false } : null)
  const [helpOpen, setHelpOpen] = useState(false)
  const e = exam.data
  if (!e) return <Loading {...exam} />
  if (sectionId && String(e.class_section_id) !== sectionId) return <Navigate to={`/exams/${id}`} replace />
  if (e.is_template) return <ExamTemplate e={e} reload={exam.reload} />
  const Heading = sectionId ? 'h2' : 'h1'
  const linked = Boolean(e.moodle_quiz_id || e.moodle_offlinequiz_id)
  const deleteExam = async () => {
    if (deleteDialog.busy || e.has_makeup_batches) return
    setDeleteDialog({ busy: true })
    try {
      const result = await api.del(`/api/exams/${e.id}?confirmed=true`)
      setDeleteDialog(null)
      sectionContext?.reloadExams()
      nav(`/sections/${e.class_section_id}`, { replace: true })
      toast(result.moodle_status === 'deleted' ? 'Đã xóa bài trên hệ thống và Moodle'
        : result.moodle_status === 'missing' ? 'Đã xóa bài trên hệ thống. Bài liên kết đã không còn trên Moodle.'
          : 'Đã xóa bài trên hệ thống')
    } catch (error) {
      setDeleteDialog({ busy: false, error: error.message })
    }
  }
  const analyzed = e.status === 'Analyzed'
  const manual = e.exam_type === 'manual', paper = e.exam_type === 'paper'
  const unassigned = e.exam_type === 'unassigned'
  const legacy = sp.get('tab')
  const defaultStep = analyzed || (legacy && legacy !== 'flow') ? 'results'
    : manual ? 'exam' : paper ? 'release' : e.moodle_quiz_id ? 'results' : 'release'
  const requestedStep = sp.get('step')
  const cur = requestedStep === 'collect' ? 'results' : requestedStep || defaultStep
  const view = sp.get('view') || (legacy && legacy !== 'flow' ? legacy : 'clo')
  const go = (k, v) => setSp(v ? { step: k, view: v } : { step: k }, { replace: true })
  const canManagePrint = !isAdmin() && paper && !e.moodle_offlinequiz_id
  const setPrint = open => {
    const next = new URLSearchParams(sp)
    if (open) next.set('print', '1')
    else next.delete('print')
    setSp(next, { replace: true })
  }
  const openPaper = async () => {
    if (unassigned) {
      await api.patch(`/api/exams/${e.id}/format`, { exam_type: 'paper' })
      await exam.reload()
      setPrint(true)
      return
    }
    const { copies } = await api.post(`/api/exams/${e.id}/copy`, { class_section_ids: [e.class_section_id], exam_type: 'paper' })
    nav(`${sectionId ? `/sections/${sectionId}` : ''}/exams/${copies[0].exam_id}?print=1`)
  }
  const nClo = new Set(e.questions.flatMap(q => (q.clos || '').split(', ').filter(Boolean))).size
  const steps = [
    { k: 'exam', label: manual ? 'Nhập điểm' : 'Đề thi', done: manual ? e.n_attempts > 0 : e.questions.length > 0,
      sub: manual ? `${e.questions.length} câu/ý · ${e.n_attempts} SV có điểm` : `${e.questions.length} câu · ${nClo} CLO` },
    !manual && { k: 'release', label: unassigned ? 'Chọn hình thức thi' : paper ? 'Thi giấy' : 'Phát hành trên Moodle', done: paper ? e.status !== 'Draft' : !!e.moodle_quiz_id,
      sub: unassigned ? 'Trực tuyến hoặc trên giấy' : paper ? 'Sinh mã đề, in đề, chấm phiếu' : e.moodle_quiz_id ? `Quiz #${e.moodle_quiz_id} trên Moodle` : 'Tạo bài trắc nghiệm cho sinh viên làm' },
    !unassigned && { k: 'results', label: 'Kết quả', sub: analyzed || manual || paper ? 'Điểm và chuẩn đầu ra' : 'Đồng bộ bài làm và phân tích', done: analyzed },
  ]
  const [publishLabel, publishTone] = publicationStatus(e)
  const needsRetry = ['failed', 'partial'].includes(e.moodle_results_state) || (e.publish_flag && !e.moodle_results_state)
  const setPublication = async publish => {
    setSending(true)
    try {
      const r = await api.patch(`/api/exams/${e.id}/publish`, { publish })
      await exam.reload()
      if (r.moodle_error) toast(`Moodle chưa xác nhận: ${r.moodle_error}`, 'red')
      else if (r.moodle_results_state === 'partial') toast(`Moodle chỉ nhận ${r.moodle.saved}/${r.moodle.sent} kết quả. Kiểm tra tài khoản rồi gửi lại.`, 'amber')
      else toast(publish ? 'Moodle đã nhận công bố' : 'Moodle đã nhận thu hồi')
    } catch (error) {
      toast(error.message, 'red')
      await exam.reload()
    } finally { setSending(false) }
  }
  const publish = <div className="pub">
    {!manual && <ReviewMode e={e} onDone={exam.reload} />}
    {(needsRetry || e.publish_flag) && <button type="button" className={needsRetry ? 'btn sm primary' : 'btn sm'} disabled={!analyzed || sending}
      onClick={() => setPublication(e.publish_flag)}>Gửi lại lên Moodle</button>}
    <button type="button" className={e.publish_flag || needsRetry ? 'btn sm' : 'btn sm primary'} disabled={!analyzed || sending}
      title={analyzed ? undefined : 'Cần phân tích bài trước'} onClick={() => setPublication(!e.publish_flag)}>
      {sending ? 'Đang gửi…' : e.publish_flag ? 'Thu hồi công bố' : 'Công bố kết quả lên Moodle'}
    </button>
  </div>
  return (
    <>
      <div className={`page-h${sectionId ? ' section-exam-header' : ''}`}>
        <div>{!sectionId && <Crumbs items={[['/courses', coursesLabel()], [`/courses/${e.course_id}`, e.course_code], [`/sections/${e.class_section_id}`, e.section_code], [null, `Bài kiểm tra #${e.id}`]]} />}
          <div className="section-exam-title-row">
            {sectionId && <Link className="small" to={`/sections/${sectionId}`} replace
              onClick={() => sectionContext?.reloadExams()}>← Về danh sách bài kiểm tra</Link>}
            {e.target_students && e.source_exam_id && <Link className="btn sm" to={`/sections/${e.class_section_id}/exams/${e.source_exam_id}?step=results&view=students`}>Nhận điểm về bài gốc</Link>}
            <Heading>{e.exam_title} {e.parent_exam_id && <Badge tone="amber">Ôn tập</Badge>}</Heading>
          </div>
          <p className="muted">{!sectionId && `${e.course_code} – ${e.course_name} · ${e.semester} · `}{TYPE_VI[e.exam_type]} ·{' '}
            {e.assessment_type === 'final' ? 'Cuối kỳ' : 'Quá trình'} · {e.questions.length} {manual ? 'câu/ý' : 'câu'} · thang điểm {e.max_score}
            {e.target_students ? ` · dành cho ${e.target_students.split(',').length} SV` : ''}</p>
        </div>
        <Flow steps={steps.filter(Boolean).map(s => ({ tab: true, label: s.label, sub: sectionId ? undefined : s.sub, done: s.done, on: cur === s.k, onClick: () => go(s.k) }))} />
        <div className="row gap wrap section-exam-actions">
          <button type="button" className="btn ghost" onClick={() => setHelpOpen(true)}>Hướng dẫn</button>
          {canManagePrint ? <button className="btn" disabled={!e.questions.some(q => !q.is_cancelled)} onClick={() => setPrint(true)}>In đề</button>
            : <PrintExam key={e.id} exam={e}>
              {close => !isAdmin() && !manual && <div className="row gap wrap mb">
                {paper ? <button className="btn" onClick={() => { close(); go('release') }}>Mở mã đề trên Moodle Offline Quiz</button>
                  : <ActionButton className="btn" onRun={openPaper}
                    confirm={unassigned ? 'Chọn thi trên giấy cho bài này để sinh mã đề?' : undefined}>
                    {unassigned ? 'Chọn thi trên giấy để sinh mã đề' : 'Tạo / mở bản thi giấy để sinh mã đề'}
                  </ActionButton>}
                {!paper && !unassigned && <span className="muted small">Bản giấy dùng lại câu hỏi cho cùng lớp và lưu kết quả riêng.</span>}
              </div>}
            </PrintExam>}
          {!isAdmin() && !unassigned && <button className="btn" onClick={() => setCopy(true)}>Dùng đề cho lượt thi khác</button>}
          <button className={`btn ${cur === 'log' ? 'on' : 'ghost'}`} onClick={() => go('log')}>Nhật ký</button>
          <button type="button" className="btn danger" onClick={() => setDeleteDialog({ busy: false })}>Xóa bài KT</button>
        </div>
      </div>
      {deleteDialog && <Modal title="Xóa bài kiểm tra" size="sm" busy={deleteDialog.busy} onClose={() => setDeleteDialog(null)}>
        {e.has_makeup_batches ? <p className="alert amber" role="alert">Bài gốc “{e.exam_title}” còn đợt thi bù. Hãy kiểm tra điểm và xóa các đợt thi bù trước khi xóa bài gốc.</p> : <>
          <p>Xóa <b>“{e.exam_title}”</b> của lớp {e.section_code}?</p>
          <p>{linked ? 'Hệ thống sẽ xóa cả hoạt động và kết quả tương ứng trên Moodle nếu còn.' : (e.publish_flag || e.moodle_results_state != null) ? 'Hệ thống sẽ kiểm tra và xóa kết quả đã gửi lên Moodle nếu có.' : 'Bài này chỉ có trên hệ thống.'}</p>
          <div className="alert amber">Xóa vĩnh viễn {e.n_attempts} bài làm, {e.n_absent} dòng vắng và điểm liên quan. Không thể hoàn tác.
            {e.weighted && <p>Bài nằm trong điểm quá trình. Cấu hình tỷ trọng sẽ bị xóa và cần thiết lập lại.</p>}
          </div>
        </>}
        {deleteDialog.error && <p className="alert red" role="alert">{deleteDialog.error}</p>}
        <div className="row gap wrap mt">
          <button type="button" className="btn" disabled={deleteDialog.busy} onClick={() => setDeleteDialog(null)}>{e.has_makeup_batches ? 'Đóng' : 'Hủy'}</button>
          {!e.has_makeup_batches && <button type="button" className="btn danger" disabled={deleteDialog.busy}
            onClick={deleteExam}>{deleteDialog.busy ? 'Đang xóa…' : 'Xác nhận xóa'}</button>}
        </div>
      </Modal>}
      {helpOpen && <Modal title="Hướng dẫn bài kiểm tra" onClose={() => setHelpOpen(false)}><p>Dùng <b>In đề</b> để xem PDF gốc hoặc mở bản thi giấy. Với bản thi giấy trên hệ thống, tại đây bạn có thể sinh mã đề, chỉnh bố cục và tải phiếu trả lời. Để chấm phiếu, mở <b>Thi giấy</b>. Với bài trực tuyến, vào <b>Phát hành trên Moodle</b> để đưa bài lên Moodle và mở <b>Kết quả</b> để lấy bài làm, phân tích và công bố điểm.</p>
        <p>Trong Kết quả, mở Điểm sinh viên để lọc sinh viên vắng. Chọn Làm bù để nhập Excel hoặc lấy điểm từ đợt thi bù. Đề trắc nghiệm có thể thi trên Moodle hoặc quét phiếu giấy.</p>

      </Modal>}
      {e.timing_alerts?.n_warning > 0 && view !== 'timing' && <div className="alert amber row gap wrap">
        <span><b>{e.timing_alerts.n_warning} lượt làm bài</b> có dấu hiệu thời gian cần xem lại.</span>
        <span className="grow" /><button className="btn sm" onClick={() => go('results', 'timing')}>Xem thời gian làm bài</button></div>}
      {cur === 'exam' && (manual ? (isAdmin() ? <AdminNote e={e} />
        : e.rubric_id ? <RubricGrades e={e} reload={exam.reload} /> : <ManualGrades e={e} reload={exam.reload} />)
        : <ExamStep e={e} reload={exam.reload} />)}
      {cur === 'release' && (isAdmin() ? <AdminNote e={e} />
        : unassigned ? <FormatPicker e={e} reload={exam.reload} />
          : paper ? <PaperFlow e={e} reload={exam.reload} revision={paperRevision} onResults={() => go('results')} /> : <Release e={e} reload={exam.reload} onNext={() => go('results')} />)}
      {cur === 'results' && <Results e={e} view={view} setView={v => go('results', v)} reload={exam.reload}
        publication={{ controls: publish, status: <Badge tone={publishTone}>{publishLabel}</Badge> }} onRelease={() => go('release')} />}
      {cur === 'log' && <Log id={id} />}
      {canManagePrint && sp.get('print') === '1' && <PaperPrint key={e.id} e={e}
        reload={() => { setPaperRevision(r => r + 1); return exam.reload() }} onClose={() => setPrint(false)} />}
      {copy && <DeployDialog e={e} onClose={() => setCopy(false)} />}
    </>
  )
}

function FormatPicker({ e, reload }) {
  const [format, setFormat] = useState('')
  return <Card title="Chọn hình thức thi">
    <p className="muted">Đã lưu đề. Để sinh viên thi trên Moodle, chọn Trực tuyến rồi bấm Tạo Quiz trên Moodle ở bước tiếp theo.</p>
    <Field label="Hình thức thi"><select value={format} onChange={event => setFormat(event.target.value)}>
      <option value="" disabled>Chọn hình thức</option>
      <option value="online">Trực tuyến trên Moodle</option>
      <option value="paper">Thi trên giấy</option>
    </select></Field>
    <ActionButton className="btn primary" disabled={!format}
      onRun={async () => { await api.patch(`/api/exams/${e.id}/format`, { exam_type: format }); await reload() }}>Xác nhận hình thức thi</ActionButton>
  </Card>
}

function AdminNote({ e }) {
  const st = e.exam_type === 'manual' ? `${e.questions.length} câu/ý · ${e.n_attempts} SV đã có điểm`
    : e.exam_type === 'paper' ? (e.moodle_offlinequiz_id ? `Offline Quiz #${e.moodle_offlinequiz_id} trên Moodle` : `Trạng thái: ${e.status}`) + ` · ${e.n_attempts} bài đã chấm`
    : e.moodle_quiz_id ? `Quiz #${e.moodle_quiz_id} trên Moodle · ${e.n_attempts} bài làm` : 'Chưa phát hành lên Moodle'
  return <Card title={e.exam_type === 'manual' ? 'Nhập điểm' : 'Phát hành và chấm bài'}>
    <p>{st}</p>
    <p className="muted small">Phát hành Quiz, in đề, chấm phiếu và nhập điểm do giảng viên phụ trách lớp thực hiện. Quản trị viên xem kết quả ở bước Kết quả và trang Kết quả CĐR.</p>
  </Card>
}

const escapeHtml = t => t.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))

function ExamStep({ e, reload }) {
  return <>
    <div className="grid2">
      <Card title={`Đề thi (${e.questions.length} câu)`}>
        <ExamQuestions questions={e.questions} />
      </Card>
      <div className="stack">
        <CloTrace e={e} reload={reload} />
        <ExamMatrix e={e} />
      </div>
    </div>
  </>
}

function Release({ e, reload, onNext }) {
  const [quiz, setQuiz] = useState(e.moodle_quiz_id || '')
  const [mcourse, setMcourse] = useState(e.moodle_course_id || '')
  const [topen, setTopen] = useState(toLocal(e.quiz_timeopen))
  const [tclose, setTclose] = useState('')
  const [shuffle, setShuffle] = useState(DEFAULT_QUIZ_SHUFFLE)
  const badTimes = topen && tclose && toUnix(tclose) <= toUnix(topen)
  return <Card title={e.moodle_quiz_id ? 'Bài trắc nghiệm trên Moodle' : 'Đưa bài lên Moodle'}>
    {e.moodle_quiz_id ?
      <div className="quiz-release">
        <div className={`quiz-linked-summary ${e.moodle_missing ? 'alert amber' : ''}`}>
          <h4>{e.moodle_pending_delete ? 'Moodle đang chờ xóa' : e.moodle_missing ? 'Không tìm thấy' : 'Đã liên kết với'} Quiz #{e.moodle_quiz_id}</h4>
          {e.moodle_course_id && <p className="small">Khóa học Moodle #{e.moodle_course_id}</p>}
        </div>
        <QuizTimes e={e} onDone={reload} />
        {e.target_students && <div className="quiz-linked-row"><p className="small muted">Nhóm được giao: chỉ {e.target_students.split(',').length} SV được giao thấy và làm được Quiz (nhóm Moodle + điều kiện truy cập).</p>
          <ActionButton className="btn" okMsg={r => `Nhóm Moodle có ${r.added.length} SV${r.skipped.length ? `, ${r.skipped.length} SV chưa ghi danh khóa học` : ''}`}
            onRun={() => api.post(`/api/exams/${e.id}/moodle/restrict`)}>Giới hạn SV trên Moodle</ActionButton></div>}
        <div className="quiz-linked-row quiz-linked-next">
          <p className="small muted">Khi sinh viên làm xong, mở Kết quả để lấy bài làm và phân tích.</p>
          <button className="btn primary" onClick={onNext}>Mở Kết quả →</button>
        </div>
      </div> :
      <div className="quiz-release">
        <div className="quiz-release-panels">
          <section className="quiz-release-panel">
            <h4>Lịch mở và đóng bài</h4>
            <QuizTimeFields open={topen} close={tclose} setOpen={setTopen} setClose={setTclose} />
          </section>
          <section className="quiz-release-panel">
            <h4>Hiển thị đề và kết quả</h4>
            <ReviewMode e={e} onDone={reload} />
            <QuizShuffleFields value={shuffle} onChange={setShuffle} />
          </section>
        </div>
        <div className="quiz-release-actions">
          <Field label="Mã khóa học trên Moodle"><input inputMode="numeric" value={mcourse} onChange={x => setMcourse(x.target.value)} /></Field>
          <ActionButton className="btn primary" disabled={!(Number(mcourse) > 0) || badTimes} okMsg={r => `Đã tạo Quiz ${r.quizid} (${r.questions} câu) trên Moodle`
            + (r.restricted ? ` – chỉ ${r.restricted.added.length} SV được giao làm được` : '') + (r.restrict_error ? ` ⚠ ${r.restrict_error}` : '')}
            onRun={async () => { const r = await api.post(`/api/exams/${e.id}/moodle/create-quiz`, { moodle_course_id: Number(mcourse),
              timeopen: toUnix(topen), timeclose: toUnix(tclose), ...shuffle }); reload(); return r }}>Tạo Quiz trên Moodle</ActionButton>
        </div>
        {!(e.target_students && e.source_exam_id) && <details className="quiz-release-manual">
          <summary>Tải XML hoặc liên kết Quiz có sẵn</summary>
          <div className="quiz-release-actions">
            <Field label="Mã bài trắc nghiệm trên Moodle"><input inputMode="numeric" value={quiz} onChange={x => setQuiz(x.target.value)} /></Field>
            <ActionButton className="btn" disabled={!(Number(quiz) > 0)} okMsg="Đã liên kết Quiz" onRun={async () => { await api.patch(`/api/exams/${e.id}/link-quiz`, { moodle_quiz_id: Number(quiz) }); reload() }}>Liên kết</ActionButton>
            <ActionButton className="btn" onRun={async () => { await api.download(`/api/exams/${e.id}/moodle-xml`, 'moodle.xml'); reload() }}>⬇ Tải file câu hỏi Moodle XML</ActionButton>
          </div>
        </details>}
      </div>}
  </Card>
}

function ResultActions({ e, reload, publication, onRelease }) {
  const online = e.exam_type === 'online'
  const untagged = online && e.moodle_quiz_id && e.questions.filter(q => !q.clos).length
  const canSync = online ? e.moodle_quiz_id : e.exam_type === 'paper' && !isAdmin() && e.moodle_offlinequiz_id
  const [showPublish, setShowPublish] = useState(false)
  return <section className="exam-result-tools" aria-label="Bài làm và công bố">
    {untagged > 0 && <div className="alert amber">Còn {untagged} câu chưa gắn CLO. <Link to={`/questions?course=${e.course_id}`}>Mở ngân hàng câu hỏi</Link> để gắn CLO trước khi lấy bài làm.</div>}
    <div className="row gap wrap">
      {!!canSync && <ActionButton className="btn sm primary" disabled={e.moodle_missing || !!untagged}
        okMsg={r => (r.analysis ? `Đã đồng bộ · Tổng số bài đã phân tích: ${r.sync.n_attempts}` : r.analysis_skipped || 'Đã đồng bộ')
          + (r.warnings?.length ? ' · ' + r.warnings.join(' · ') : '')}
        onRun={async () => { const r = await api.post('/api/exams/' + e.id + '/sync'); await reload(); return r }}>
        Lấy bài làm và phân tích
      </ActionButton>}
      {online && !e.moodle_quiz_id && !isAdmin() && <button className="btn" onClick={onRelease}>Thiết lập Quiz trên Moodle</button>}
      {e.n_attempts > 0 && <ActionButton className="btn sm" okMsg="Đã phân tích lại"
        onRun={async () => { await api.post('/api/exams/' + e.id + '/analyze'); await reload() }}>Phân tích lại</ActionButton>}
      <span className="small muted grow" title={e.last_synced_at ? 'Đồng bộ ' + e.last_synced_at.replace('T', ' ') : undefined}>
        {e.n_attempts} bài làm · {e.n_absent} vắng
      </span>
      {e.status === 'Analyzed' && <>
        <span role="status">{publication.status}</span>
        <button type="button" className="btn sm" aria-expanded={showPublish}
          onClick={() => setShowPublish(v => !v)}>{showPublish ? 'Thu gọn' : 'Công bố'} {showPublish ? '▴' : '▾'}</button>
      </>}
    </div>
    {e.status === 'Analyzed' && showPublish && publication.controls}
  </section>
}

function Results({ e, view, setView, reload, publication, onRelease }) {
  const analyzed = e.status === 'Analyzed'
  const views = [['clo', 'Chuẩn đầu ra (CLO)'], ['overview', 'Tổng quan điểm'], ['items', 'Phân tích câu hỏi'], ['review', 'Gợi ý ôn tập'], ['students', 'Điểm sinh viên'],
    e.exam_type === 'online' && ['timing', 'Thời gian làm bài']].filter(Boolean)
  const can = k => analyzed || (k === 'timing' && e.exam_type === 'online' && e.status === 'Synced')
    || (k === 'students' && ['manual', 'online', 'paper'].includes(e.exam_type) && (e.n_attempts > 0 || e.n_absent > 0))
  return <>
    <ResultActions e={e} reload={reload} publication={publication} onRelease={onRelease} />
    {views.some(([key]) => can(key)) && <div className="result-nav row gap wrap mb">
      <div className="tabs grow mb0">{views.filter(([k]) => can(k)).map(([k, l]) => <button key={k} className={view === k ? 'on' : ''} onClick={() => setView(k)}>
        {l}{k === 'timing' && e.timing_alerts?.n_warning ? <span className="tab-badge">{e.timing_alerts.n_warning}</span> : null}</button>)}</div>
      {analyzed && <div className="row gap wrap">
        <Link className="btn sm" to={`/sections/${e.class_section_id}/stats?exam=${e.id}`}>Thống kê lớp</Link>
        <ActionButton className="btn sm" onRun={() => api.download(`/api/reports/exams/${e.id}/bm6c.xlsx`, `BM6c_${e.section_code}.xlsx`)}>Xuất BM6c</ActionButton>
      </div>}
    </div>}
    {!can(view) ? <div className="alert">Chưa có kết quả phân tích.
      {e.exam_type === 'manual' ? ' Mở Nhập điểm để ghi điểm cho sinh viên.' : e.exam_type === 'paper' ? ' Chấm phiếu ở mục Thi giấy.' : ''}</div> : <>
      {view === 'clo' && <CloTrace e={e} reload={reload} />}
      {view === 'overview' && <Overview id={e.id} />}
      {view === 'items' && <Items id={e.id} manual={e.exam_type === 'manual'} />}
      {view === 'review' && <MaterialReview e={e} />}
      {view === 'students' && <Students e={e} reload={reload} />}
      {view === 'timing' && <Timing examId={e.id} sectionCode={e.section_code} />}
    </>}
  </>
}

function CloTrace({ e, reload }) {
  const analyzed = e.status === 'Analyzed'
  const st = useApi(analyzed ? `/api/exams/${e.id}/clo-summary` : null, [e.status])
  const bm6 = useApi(`/api/class-sections/${e.class_section_id}/clo-results`, [e.status, e.counts_for_clo])
  const qs = e.questions.filter(q => !q.is_cancelled)
  const total = qs.reduce((a, q) => a + q.points, 0) || 1
  const codes = [...new Set(qs.flatMap(q => (q.clos || '').split(', ').filter(Boolean)))].sort()
  const rate = c => (st.data || []).find(x => x.clo_code === c && x.n_evaluated)
  return <Card title="Kết quả theo CLO" actions={e.source_exam_id && e.target_students ? <Link className="btn sm" to={`/sections/${e.class_section_id}/exams/${e.source_exam_id}?step=results&view=students`}>Về bài gốc để nhận điểm</Link> : <ActionButton className={`btn sm ${e.counts_for_clo ? '' : 'ghost'}`} title="Gộp bài này vào kết quả CLO của lớp (PI, PLO)"
    okMsg={r => r.counts_for_clo ? 'Bài này được tính vào kết quả của lớp' : 'Bài này không còn được tính vào kết quả của lớp'}
    onRun={async () => { const r = await api.patch(`/api/exams/${e.id}/evidence`, { counts_for_clo: !e.counts_for_clo }); reload(); return r }}>
    {e.counts_for_clo ? 'Bỏ bài khỏi kết quả chung của lớp' : 'Tính bài vào kết quả chung của lớp'}</ActionButton>}>
    <div className="trace head"><span>Câu hỏi trong bài</span><span>Chuẩn đầu ra (CLO)</span><span>Điểm</span><span>SV đạt trong bài này</span><span>Kết quả của cả lớp</span></div>
    {codes.map(c => {
      const q = qs.filter(x => (x.clos || '').split(', ').includes(c)), pts = q.reduce((a, x) => a + x.points, 0)
      const r = rate(c), b = bm6.data?.clos.find(x => x.clo_code === c)
      return <div className="trace" key={c}>
        <div className="qchips">{q.map(x => <span key={x.question_id} className="qchip" title={x.content}>C{x.order_index}</span>)}</div>
        <div><b>{c}</b>{b?.description && <small className="clip2">{b.description}</small>}</div>
        <div><b>{Math.round(pts * 100) / 100} đ</b><small>{Math.round(100 * pts / total)}% bài</small></div>
        <div>{r ? <><b>{r.n_achieved}/{r.n_evaluated} SV · {Math.round(100 * r.n_achieved / r.n_evaluated)}%</b>
          <small>{r.pass_threshold_pct == null ? 'Chưa tải được ngưỡng đạt' : `đạt khi ≥ ${r.pass_threshold_pct}% điểm CLO`}</small></>
          : <span className="muted small">{analyzed ? '—' : 'chưa phân tích'}</span>}</div>
        <div>{b?.n_evaluated ? <><b>{fmtPct(b.achieved_pct)}</b> <Achieved ok={Number(b.achieved_pct) + 1e-9 >= Number(b.target_pct)} /><small>chỉ tiêu {Number(b.target_pct)}% SV</small></>
          : <span className="muted small">{analyzed && e.counts_for_clo && b?.evidence_type && b.evidence_type !== 'any' && b.evidence_type !== e.assessment_type
              ? `chưa có – theo kế hoạch đánh giá, ${c} chỉ lấy bài ${b.evidence_type === 'final' ? 'Cuối kỳ' : 'Quá trình'} (bài này là ${e.assessment_type === 'final' ? 'Cuối kỳ' : 'Quá trình'}). Kiểm tra loại minh chứng trong kế hoạch đo CLO.`
              : 'chưa có'}</span>}</div>
      </div>
    })}
    <p className="small muted mt">Cách tính chỉ dùng để đếm số sinh viên đạt của <b>cả lớp</b>, không đánh giá riêng từng sinh viên. <Link to={`/sections/${e.class_section_id}/clo`}>Xem kết quả chuẩn đầu ra của lớp →</Link></p>
  </Card>
}

function ExamMatrix({ e }) {
  const qs = e.questions.filter(q => !q.is_cancelled)
  const chapters = [...new Map(qs.map(q => [q.outline_id ?? null, { outline_id: q.outline_id ?? null, chapter_number: q.chapter }])).values()]
    .sort((a, b) => (a.chapter_number ?? 99) - (b.chapter_number ?? 99))
  const cells = qs.map(q => ({ outline_id: q.outline_id ?? null, bloom_level_id: q.bloom_level_id }))
  const count = (o, b) => qs.filter(q => (q.outline_id ?? null) === o && (b === 'sum' || q.bloom_level_id === b)).length || ''
  return <Card title="Ma trận đề (chương × mức độ nhận thức)">
    <MatrixTable chapters={chapters} cells={cells} blooms={[1, 2, 3, 4, 5, 6]} render={count} />
  </Card>
}

const FILE_VI = { question: 'Đề thi', answer: 'Phiếu trả lời', correction: 'Đáp án' }

function PaperPrint({ e, reload, onClose }) {
  const st = useApi(`/api/exams/${e.id}/paper`)
  return <Modal title="In đề thi giấy" wide onClose={onClose}>
    {st.data ? <PaperSystem e={e} st={st.data} reload={() => Promise.all([st.reload(), reload()])} printOnly /> : <Loading {...st} />}
  </Modal>
}

function PaperFlow({ e, reload, revision, onResults }) {
  const st = useApi(`/api/exams/${e.id}/paper`, [e.status, e.moodle_offlinequiz_id, revision])
  const [mode, setMode] = useState(null)
  if (!st.data) return <Loading {...st} />
  const m = st.data.mode || mode
  const rl = () => Promise.all([st.reload(), reload()])
  if (m) return <>
    {!st.data.mode && <button className="btn sm" onClick={() => setMode(null)}>← Chọn lại cách chấm</button>}
    {m === 'system' ? <PaperSystem e={e} st={st.data} reload={rl} /> : <PaperMoodle e={e} reload={rl} onResults={onResults} />}
  </>
  return <Card title="Bài thi giấy – chọn cách làm">
    <div className="stack">
      <button className="btn block" onClick={() => setMode('system')}><b>In và chấm ngay trên hệ thống</b>&nbsp;– sinh mã đề, xem trước đề (1 hoặc 2 cột), phiếu trả lời; chấm bằng ảnh quét / ảnh chụp điện thoại</button>
      <button className="btn block" onClick={() => setMode('moodle')}><b>Dùng Moodle Offline Quiz</b>&nbsp;– Moodle sinh đề, phiếu; tải phiếu quét lên Moodle để Moodle chấm, hệ thống đồng bộ về</button>
    </div>
  </Card>
}

function openOfflineQuiz(event) {
  event.preventDefault()
  const { pathname, search } = new URL(event.currentTarget.href)
  openMoodle(pathname + search)
}

function PaperMoodle({ e, reload, onResults }) {
  const [f, setF] = useState({ moodle_course_id: e.moodle_course_id || '', numgroups: 2, shuffle_questions: true, shuffle_answers: true, file_format: 'pdf', intro: '' })
  const oq = useApi(e.moodle_offlinequiz_id ? `/api/exams/${e.id}/moodle/offlinequiz` : null, [e.moodle_offlinequiz_id])
  const o = oq.data
  if (!e.moodle_offlinequiz_id) return (
    <Card title="Tạo đề thi giấy trên Moodle">
      <p className="muted">Moodle (plugin <b>Offline Quiz</b>) sinh <b>đề in</b>, <b>phiếu trả lời</b> và <b>đáp án</b> cho từng mã đề từ bộ câu hỏi này.
        Sau khi thi, phiếu được quét và tải lên Moodle – <b>Moodle nhận diện và chấm điểm</b>; hệ thống kéo kết quả về để phân tích.</p>
      <div className="grid2">
        <Field label="Mã khóa học trên Moodle"><input className="num" value={f.moodle_course_id} onChange={x => setF({ ...f, moodle_course_id: x.target.value })} /></Field>
        <Field label="Số mã đề"><select value={f.numgroups} onChange={x => setF({ ...f, numgroups: Number(x.target.value) })}>
          {[1, 2, 3, 4, 5, 6].map(n => <option key={n} value={n}>{n} mã đề ({'ABCDEF'.slice(0, n).split('').join(', ')})</option>)}</select></Field>
        <Field label="Định dạng đề in"><select value={f.file_format} onChange={x => setF({ ...f, file_format: x.target.value })}>
          <option value="pdf">PDF</option><option value="docx">Word (.docx) – sửa được trước khi in</option></select></Field>
        <div>
          <label className="row gap check"><input type="checkbox" checked={f.shuffle_questions} onChange={x => setF({ ...f, shuffle_questions: x.target.checked })} /> Xáo trộn thứ tự câu giữa các mã đề</label>
          <label className="row gap check"><input type="checkbox" checked={f.shuffle_answers} onChange={x => setF({ ...f, shuffle_answers: x.target.checked })} /> Xáo trộn phương án</label>
        </div>
      </div>
      <Field label="Lời dặn in ở đầu đề (tùy chọn)"><textarea rows={2} value={f.intro} placeholder="VD: Thời gian làm bài 30 phút. Không sử dụng tài liệu." onChange={x => setF({ ...f, intro: x.target.value })} /></Field>
      <ActionButton className="btn primary mt" disabled={!f.moodle_course_id || !e.questions.length} okMsg={r => `Moodle đã tạo ${r.groups.length} mã đề – tải đề và phiếu để in`}
        onRun={async () => { const r = await api.post(`/api/exams/${e.id}/moodle/create-offlinequiz`, { ...f, moodle_course_id: Number(f.moodle_course_id), intro: f.intro ? `<p>${escapeHtml(f.intro)}</p>` : '' }); reload(); return r }}>⇪ Tạo đề thi giấy trên Moodle</ActionButton>
    </Card>)
  return <>
    <Card title="Đề thi & phiếu trả lời để in" actions={o && <a className="btn sm" href={o.url} target="_blank" rel="noreferrer" onClick={openOfflineQuiz}>Mở trên Moodle ↗</a>}>
      <Loading {...oq} />
      {o && <>
        <p className="muted">Moodle đã sinh sẵn {o.groups.length} mã đề (Offline Quiz #{o.offlinequizid}). In <b>đề thi</b> và <b>phiếu trả lời</b> của mỗi mã đề; giữ <b>đáp án</b> để đối chiếu.</p>
        <table className="tbl compact"><thead><tr><th>Mã đề</th><th>Số câu</th><th>Tệp</th></tr></thead>
          <tbody>{o.groups.map(g => <tr key={g.letter}><td><b>{g.letter}</b></td><td>{g.questions}</td>
            <td><div className="row gap wrap">{g.files.map(x => <ActionButton key={x.filename} className="btn sm" onRun={() => api.download(x.download, x.filename)}>
              ⬇ {FILE_VI[x.kind]} ({x.filename.split('.').pop().toUpperCase()}, {Math.round(x.filesize / 1024)} KB)</ActionButton>)}</div></td></tr>)}</tbody></table>
        <ActionButton className="btn primary mt" onRun={() => api.download(o.zip, 'de_thi_giay.zip')}>⬇ Tải tất cả (.zip)</ActionButton>
      </>}
    </Card>
    <Card title="Quét phiếu – Moodle nhận diện & chấm">
      <ol className="steps small">
        <li>SV ghi <b>MSSV</b> bằng cách đánh dấu các ô số và làm bài trên phiếu trả lời của đúng mã đề.</li>
        <li>Quét phiếu thành ảnh (PNG/JPG/TIFF, nên 200–300 dpi) hoặc nén nhiều ảnh thành <b>.zip</b>, rồi tải lên Moodle:
          {o && <> <a href={o.uploadurl} target="_blank" rel="noreferrer" onClick={openOfflineQuiz}>Tải phiếu đã quét lên Moodle ↗</a></>}</li>
        <li>Moodle nhận diện MSSV, mã đề, các ô đã đánh dấu và chấm điểm. Phiếu mờ/sai MSSV được đưa vào danh sách cần sửa
          {o && <> – <a href={o.correcturl} target="_blank" rel="noreferrer" onClick={openOfflineQuiz}>sửa lỗi phiếu trên Moodle ↗</a></>}.</li>
      </ol>
      {o && <div className="stats mt">
        <Stat label="Bài đã chấm trên Moodle" value={o.results} tone="green" />
        <Stat label="Ảnh phiếu đang chờ chấm" value={o.pending} tone={o.pending ? 'amber' : ''} />
        <Stat label="Phiếu cần sửa trên Moodle" value={o.errorpages} tone={o.errorpages ? 'red' : ''} />
      </div>}
      <div className="row gap wrap">
        <ActionButton className="btn" okMsg={r => `Moodle đã chấm ${r.results} bài${r.errorpages ? ` – ${r.errorpages} phiếu cần sửa trên Moodle` : ''}`}
          onRun={async () => { const r = await api.post(`/api/exams/${e.id}/moodle/process-scans`); oq.setData(r); return r }}>Cho Moodle chấm phiếu đang chờ</ActionButton>
        <button className="btn" disabled={oq.loading} onClick={() => oq.reload()}>Cập nhật trạng thái</button>
        <ActionButton className="btn primary" disabled={oq.loading || !!oq.error || !o?.results || !!o.pending || !!o.errorpages}
          onRun={async () => { const result = await api.post(`/api/exams/${e.id}/sync`); await reload(); onResults(); return result }}>
          Đồng bộ điểm và phân tích
        </ActionButton>
      </div>
    </Card>
  </>
}

function PageRow({ e, r, p, openPage, onReview }) {
  const put = verdict => async () => { const x = await api.put(`/api/exams/${e.id}/questions/${r.question_id}/page-review`, { material_id: p.material_id, page_no: p.page_no, verdict }); onReview(); return x }
  return <div className="row gap wrap">
    <a href="#" onClick={ev => { ev.preventDefault(); openPage(p.url) }}>{p.material_title} – trang {p.page_no} ↗</a>
    {p.title && <span className="muted">· {p.title}</span>}
    <span className="muted small" title={p.found_by === 'bm25' ? 'Trang được BM25 tìm ra (khớp từ khóa của câu hỏi và đáp án đúng)' : 'Trang được embedding tìm ra (gần nghĩa, không trùng từ khóa)'}>
      [{p.found_by === 'bm25' ? 'BM25' : 'Embedding'}{p.cosine != null ? ` · cos ${p.cosine.toFixed(2)}` : p.gate === 'lexical' ? ' · cổng từ khóa' : ''}]</span>
    {p.verdict === 'ok' ? <><Badge tone="green">GV xác nhận đúng</Badge><ActionButton className="btn sm ghost" okMsg="Đã bỏ đánh giá" onRun={put(null)}>↺</ActionButton></>
      : <><ActionButton className="btn sm ghost" title="Trang này giúp ôn đúng kiến thức của câu" okMsg="Đã ghi: trang đúng" onRun={put('ok')}>✓ Đúng</ActionButton>
        <ActionButton className="btn sm ghost" title="Trang không liên quan: bỏ khỏi gợi ý, hệ thống lấy trang kế tiếp" okMsg={e.publish_flag ? 'Đã bỏ trang – bấm Gửi lại lên Moodle để sinh viên thấy thay đổi' : 'Đã bỏ trang – SV sẽ không nhận trang này khi công bố'} onRun={put('reject')}>✕ Sai</ActionButton></>}
  </div>
}

function RagStatus({ st }) {
  if (!st) return null
  const g = st.generation
  return <p className="muted small">
    <b>Tìm trang:</b> BM25{st.retrieval.embedding_ready ? ` + embedding ${st.retrieval.embedding_model.split('/').pop()} (cổng cos ≥ ${st.retrieval.min_similarity})` : ' + cổng từ khóa (máy chủ chưa cài embedding)'} – không dùng mô hình sinh chữ.{' '}
    <b>Sinh lời giải thích:</b> {!g.enabled ? 'tắt' : g.available ? `Ollama ${g.model}` : `Ollama ${g.model} chưa chạy – SV vẫn nhận danh sách trang`}.
  </p>
}

function MaterialReview({ e }) {
  const sg = useApi(`/api/exams/${e.id}/material-suggestions`, [e.status])
  const st = useApi('/api/rag/status')
  const openPage = (url) => { const at = (url || '').indexOf('/pluginfile.php/'); if (at >= 0) openMoodle(url.slice(at)) }
  const rows = sg.data || []
  const any = rows.some(r => r.pages.length || r.rejected_pages?.length)
  const retried = useRef(false)
  useEffect(() => {
    if (sg.data && !any && !retried.current) { retried.current = true; const t = setTimeout(() => sg.reload(), 4000); return () => clearTimeout(t) }
  }, [sg.data, any])
  const update = (qid, explanation) => sg.setData(d => d.map(q => q.question_id === qid ? { ...q, explanation } : q))
  const restore = (r, x) => async () => { const out = await api.put(`/api/exams/${e.id}/questions/${r.question_id}/page-review`, { material_id: x.material_id, page_no: x.page_no, verdict: null }); sg.reload(); return out }
  return <Card title="Gợi ý ôn từ học liệu cho từng câu" actions={<><Link className="btn sm" to={`/exams/${e.id}/rag-check`}>Kiểm chứng truy xuất</Link><GenerateAll examId={e.id} rows={rows} onChange={update} /></>}>
    <p className="muted small mt0">Sinh viên làm sai câu nào sẽ được gợi ý đọc lại các trang giáo trình / slide của lớp ở cột bên phải. Hệ thống <b>tìm</b> trang bằng nội dung câu hỏi và đáp án đúng
      (BM25), rồi <b>kiểm chứng</b> bằng độ gần nghĩa (embedding): trang có cos thấp hơn ngưỡng thì không gợi ý. Bấm <b>✓ Đúng</b> / <b>✕ Sai</b> cho từng trang – trang sai sẽ bị bỏ khỏi gợi ý gửi SV ở lần công bố kế tiếp (bài đã công bố thì bấm Công bố lại để SV thấy thay đổi),
      và các nhãn này là số liệu đo độ chính xác của phần tìm trang.</p>
    <p className="muted small">Lời giải thích là phần riêng, do mô hình ngôn ngữ (Ollama) <b>viết</b> chỉ từ các trang đã tìm, có trích trang sau mỗi ý; câu nào không trích được trang thì bị bỏ.
      Mô hình vẫn có thể viết sai – đọc kiểm tra và <b>Loại bỏ</b> (SV vẫn nhận danh sách trang).</p>
    <RagStatus st={st.data} />
    <Loading {...sg} />
    {sg.data && !any && <div className="alert">Chưa có gợi ý nào. Lớp cần có học liệu ở trạng thái "Đã nạp" – mở lớp, tab <Link to={`/sections/${e.class_section_id}?tab=materials`}>Học liệu</Link> để tải giáo trình lên.</div>}
    {any && <table className="tbl"><thead><tr><th className="num-c">Câu</th><th>Nội dung</th><th className="num-c">SV sai</th><th>Trang nên đọc lại</th></tr></thead>
      <tbody>{rows.map(r => <tr key={r.question_id}><td className="num-c">{r.question_no}</td><td className="small">{r.content}</td>
        <td className="num-c">{r.n_wrong}</td>
        <td className="small">{r.pages.length ? r.pages.map((p, i) => <PageRow key={i} e={e} r={r} p={p} openPage={openPage} onReview={sg.reload} />) : <div className="muted">Không có trang phù hợp{r.closest && <span className="small"> – trang gần nhất: {r.closest.title || `trang ${r.closest.page_no}`} (trang {r.closest.page_no}, cos {r.closest.cosine.toFixed(2)} &lt; ngưỡng {r.closest.threshold.toFixed(2)})</span>}</div>}
          {r.rejected_pages?.map((x, i) => <div key={'x' + i} className="muted">
            <s>{x.material_title} – trang {x.page_no}</s> – GV đã bỏ <ActionButton className="btn sm ghost" okMsg="Đã khôi phục trang" onRun={restore(r, x)}>↺ Khôi phục</ActionButton></div>)}
          {r.pages.length > 0 && <Explanation examId={e.id} q={r} onChange={update} openPage={openPage} />}</td></tr>)}</tbody></table>}
  </Card>
}

function Overview({ id }) {
  const { data: o, ...st } = useApi(`/api/exams/${id}/overview`)
  if (!o) return <Loading {...st} />
  return (
    <>
      <div className="stats">
        <Stat label="SV dự thi" value={o.n_students} sub={`${o.n_absent} vắng`} />
        <Stat label="Điểm trung bình" value={fmtNum(o.mean)} sub={`/ ${o.max_score}`} />
        <Stat label="Thấp nhất – cao nhất" value={`${o.min} – ${o.max}`} />
        <Stat label="Tỷ lệ ≥ 50% thang điểm" value={`${o.pass_rate}%`} tone={o.pass_rate >= 50 ? 'green' : 'red'} />
        <Stat label={`Độ tin cậy của đề (${o.reliability || "KR-20"})`} value={o.kr20 == null ? '–' : fmtNum(o.kr20)} sub={o.kr20 == null ? '' : o.kr20 >= 0.7 ? 'đạt (≥ 0,7)' : 'thấp (< 0,7) – đề ít câu / ít phân hóa'} tone={o.kr20 == null ? '' : o.kr20 >= 0.7 ? 'green' : 'amber'} />
      </div>
      <Card title="Phổ điểm">
        <Histogram labels={o.histogram.map(h => h.range)} counts={o.histogram.map(h => h.count)} xTitle={`Khoảng điểm (thang ${o.max_score})`} />
      </Card>
    </>
  )
}

function Items({ id, manual }) {
  const { data, ...st } = useApi(`/api/exams/${id}/item-stats`)
  const [open, setOpen] = useState(null)
  if (!data) return <Loading {...st} />
  const flagged = data.filter(d => !['Tốt', 'Chấp nhận được'].includes(d.classification))
  const hasT = data.some(d => d.median_time_sec != null)
  return (
    <>
      <div className="stats">
        <Stat label="Số câu" value={data.length} />
        <Stat label="Câu tốt / chấp nhận" value={data.length - flagged.length} tone="green" />
        <Stat label="Câu cần xem lại" value={flagged.length} tone={flagged.length ? 'amber' : ''} />
        <Stat label="DI âm (nghi sai đáp án)" value={data.filter(d => Number(d.di_value) < 0).length} tone="red" />
      </div>
      <Card title="Độ khó p và độ phân biệt DI từng câu">
        <ItemScatter data={data} />
        <p className="muted">Ngưỡng tham khảo: p ∈ [0,25; 0,85]; DI ≥ 0,3 tốt, 0,2–0,3 chấp nhận, &lt; 0,2 cần xem lại, &lt; 0 cần kiểm tra đáp án (Ebel &amp; Frisbie, 1991).
          {manual && ' Câu/ý nhập điểm: p = điểm trung bình / điểm tối đa; DI = chênh lệch tỷ lệ điểm trung bình nhóm 27% cao nhất và thấp nhất.'}</p>
      </Card>
      <Card title="Bảng chỉ số câu hỏi">
        <table className="tbl">
          <thead><tr><th>#</th><th>ID</th><th>Nội dung</th><th>Chương</th><th>CLO</th><th>p</th><th>DI</th>{hasT && <th title="Trung vị thời gian trả lời của lớp (Moodle Quiz)">TG trả lời</th>}<th>Phân loại</th><th /></tr></thead>
          <tbody>{data.map(d => <Fragment key={d.question_id}>
            <tr>
              <td>{d.order_index}</td><td>{d.question_id}</td><td className="clip">{d.content}</td><td>{d.chapter}</td><td>{d.clos}</td>
              <td className={`num-c ${pClass(d.p_value)}`}>{fmtNum(d.p_value, 3)}</td><td className={`num-c ${diClass(d.di_value)}`}>{fmtNum(d.di_value, 3)}</td>
              {hasT && <td className="num-c">{d.median_time_sec != null ? `${d.median_time_sec}″` : '—'}</td>}
              <td><Badge tone={CLS_TONE[d.classification] || 'gray'}>{d.classification}</Badge></td>
              <td><button className="btn sm ghost" onClick={() => setOpen(open === d.question_id ? null : d.question_id)}>{open === d.question_id ? '▲' : 'Phương án ▼'}</button></td>
            </tr>
            {open === d.question_id && <tr key={`${d.question_id}-x`} className="sub"><td colSpan={hasT ? 10 : 9}>
              <div className="dist">{d.distribution.map(x => {
                const pct = 100 * x.n / d.n_students
                return <div key={x.label} className="dist-row"><span className="dl">{x.label}{x.is_correct && ' ✓'}</span>
                  <span className="bar"><i style={{ width: `${pct}%` }} className={x.is_correct ? 'ok' : ''} /></span><span>{x.n} SV ({pct.toFixed(1)}%)</span></div>
              })}</div>
            </td></tr>}
          </Fragment>)}</tbody>
        </table>
      </Card>
    </>
  )
}

const SRC_VI = { moodle: 'Moodle Quiz', paper: 'Phiếu (Moodle chấm)', scan: 'Phiếu (hệ thống chấm)', manual: 'Nhập điểm' }

function Students({ e, reload }) {
  const { id, class_section_id: cs } = e
  const { data, ...st } = useApi(`/api/exams/${id}/students`)
  const nav = useNavigate()
  const [batch, setBatch] = useState(false)
  const [makeup, setMakeup] = useState(null)
  const [onlyAbsent, setOnlyAbsent] = useState(false)
  const canBatch = !e.target_students && !e.rubric_id && auth.user()?.role === 'lecturer'
  const canEdit = canBatch && ['manual', 'online'].includes(e.exam_type) && data?.some(d => d.status === 'absent' || d.is_makeup)
  const refresh = () => Promise.all([st.reload(), reload()])
  const recordZero = async student => {
    const book = await api.get(`/api/exams/${id}/grades`)
    await api.put(`/api/exams/${id}/grades`, { rows: [{ student_id: student.student_id, absent: false,
      expected_status: 'absent', grading_note: 'Vắng không có lý do · ghi 0 điểm',
      scores: Object.fromEntries(book.items.map(item => [item.question_id, 0])) }], analyze: true })
    await refresh()
  }
  if (!data) return <Loading {...st} />
  const absent = data.filter(d => d.status === 'absent')
  const filtered = onlyAbsent && absent.length > 0
  const showNote = e.exam_type === 'manual' || data.some(d => d.grading_note)
  const showVersion = data.some(d => d.version_code)
  const rawMax = e.questions.reduce((sum, q) => sum + Number(q.points), 0)
  const scaled = d => rawMax ? Number((Number(d.total_score) * e.max_score / rawMax).toFixed(2)) : d.total_score
  return (
    <Card title="Điểm từng sinh viên" actions={<div className="row gap wrap">
      <span className="muted small">{data.length} sinh viên · {absent.length} vắng</span>
      {canBatch && absent.length > 0 && <button className="btn sm primary" onClick={() => setBatch(true)}>Làm bù ({absent.length} SV vắng)</button>}
      {absent.length > 0 && <button type="button" className="btn sm" aria-pressed={filtered}
        onClick={() => setOnlyAbsent(!filtered)}>{filtered ? 'Xem tất cả' : 'Chỉ xem sinh viên vắng'}</button>}
    </div>}>
      <div className="grid-wrap" role="region" aria-label="Cuộn bảng điểm sinh viên" tabIndex={0}><table className="tbl student-grades" aria-label="Điểm từng sinh viên">
        <thead><tr><th>Mã sinh viên</th><th>Họ và tên</th><th>Nguồn điểm</th>
          {showVersion && <th className="c">Mã đề</th>}<th className="num-c">Điểm bài làm / {e.max_score}</th>
          {showNote && <th>Ghi chú</th>}{canEdit && <th className="c">Thao tác</th>}</tr></thead>
        <tbody>{(filtered ? absent : data).map(d => <tr key={d.attempt_id} className={`click ${d.status === 'absent' ? 'absent-row' : ''}`} onClick={() => nav(`/sections/${cs}/students/${d.student_id}?exam=${id}`)}>
          <td className="nowrap">{d.student_code}</td><td><Link to={`/sections/${cs}/students/${d.student_id}?exam=${id}`} onClick={ev => ev.stopPropagation()}>{d.full_name}</Link></td>
          <td>{d.status === 'absent' ? <Badge>Vắng</Badge> : d.is_makeup ? <Badge tone="blue">Làm bù</Badge> : SRC_VI[d.source] || d.source}</td>
          {showVersion && <td className="c nowrap">{d.version_code || '—'}</td>}<td className="num-c">{d.status === 'absent' ? '—' : scaled(d)}</td>
          {showNote && <td className="wrap-cell">{d.grading_note || '—'}</td>}
          {canEdit && <td className="grade-actions" onClick={ev => ev.stopPropagation()}><div className="row gap wrap">
            {(d.status === 'absent' || Boolean(d.is_makeup)) && <button type="button" className="btn sm"
              onClick={() => setMakeup(d)}>{d.is_makeup ? 'Sửa điểm làm bù' : 'Nhập riêng'}</button>}
            {d.status === 'absent' && e.exam_type === 'manual' && e.assessment_type === 'process' && <ActionButton className="btn sm ghost"
              confirm="Xác nhận sinh viên vắng không có lý do để ghi 0 điểm?"
              okMsg="Đã ghi 0 điểm và phân tích lại" onRun={() => recordZero(d)}>Ghi 0 điểm</ActionButton>}
          </div></td>}
        </tr>)}
        {!data.length && <tr><td className="table-empty" colSpan={4 + Number(showVersion) + Number(showNote) + Number(canEdit)}>Chưa có điểm sinh viên.</td></tr>}</tbody>
      </table></div>
      {batch && <MakeupBatch exam={e} onClose={() => setBatch(false)} onSaved={async () => { setBatch(false); await refresh() }} />}
      {makeup && <MakeupGrade exam={e} student={makeup} onClose={() => setMakeup(null)}
        onSaved={async () => { setMakeup(null); await refresh() }} />}
    </Card>
  )
}

function Log({ id }) {
  const { data, ...st } = useApi(`/api/exams/${id}/sync-runs`)
  if (!data) return <Loading {...st} />
  const K = { moodle: 'Đồng bộ Moodle', paper: 'Đồng bộ bài giấy (Moodle)', scan: 'Chấm phiếu trên hệ thống', manual: 'Nhập điểm', analyze: 'Phân tích' }
  const status = { success: 'Thành công', failed: 'Thất bại', running: 'Đang xử lý', partial: 'Hoàn tất một phần' }
  return <Card><table className="tbl" aria-label="Nhật ký xử lý bài kiểm tra"><thead><tr><th className="num-c">Mã lượt</th><th>Thao tác</th><th>Bắt đầu</th><th>Kết thúc</th><th className="c">Trạng thái</th><th className="num-c">Số bài làm</th><th className="num-c">Số SV vắng</th><th>Ghi chú</th></tr></thead>
    <tbody>{data.map(r => <tr key={r.id}><td className="num-c">{r.id}</td><td>{K[r.kind] ?? r.kind}</td><td className="nowrap">{r.started_at?.replace('T', ' ') || '—'}</td><td className="nowrap">{r.finished_at?.replace('T', ' ') || '—'}</td>
      <td className="c"><Badge tone={r.status === 'success' ? 'green' : r.status === 'failed' ? 'red' : 'gray'}>{status[r.status] ?? r.status}</Badge></td><td className="num-c">{r.n_attempts ?? '—'}</td><td className="num-c">{r.n_absent ?? '—'}</td><td className="text-cell">{r.message || '—'}</td></tr>)}
      {!data.length && <tr><td className="table-empty" colSpan={8}>Chưa có nhật ký xử lý.</td></tr>}</tbody></table></Card>
}
