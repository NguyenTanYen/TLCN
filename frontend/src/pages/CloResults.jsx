import { useState } from 'react'
import { PageHelp } from '../components/Help'
import { AttainmentChart } from '../components/ChartKit'
import { Link, useOutletContext, useParams, useSearchParams } from 'react-router-dom'
import { api, fmtPct } from '../api'
import { C } from '../charts'
import { Achieved, ActionButton, Badge, Card, Field, Flow, Loading, Modal, Stat, TableScroll, diClass } from '../components/ui'
import { CloTrend, ImprovementActions } from '../components/Improvement'
import { useApi } from '../hooks'

const EVID = { process: 'Quá trình', final: 'Cuối kỳ', any: 'Quá trình + Cuối kỳ' }

export default function CloResults() {
  const { id } = useParams()
  const { section: cs, exams: classExams } = useOutletContext()
  const res = useApi(`/api/class-sections/${id}/clo-results`)
  const course = useApi(cs ? `/api/courses/${cs.course_id}?semester_id=${cs.semester_id}` : null)
  const exams = classExams.filter(x => x.status === 'Analyzed')
  const [sp, setSp] = useSearchParams()
  const tab = ['bm6a', 'bm6b', 'bm6c'].includes(sp.get('tab')) ? sp.get('tab') : 'bm6b'
  const [evid, setEvid] = useState(null)
  const [plan, setPlan] = useState(null)
  const r = res.data
  if (!r) return <Loading {...res} />
  const cr = r.course_result
  const planned = course.data?.clos.filter(c => c.plan).length ?? 0
  return (
    <>
      <div className="section-panel-heading">
        <h2>Kết quả chuẩn đầu ra của lớp</h2>
        <ActionButton className="btn primary" onRun={() => api.download(`/api/reports/class-sections/${id}/bm6.xlsx`, `BM6_${cs?.section_code || id}.xlsx`)}>⬇ Xuất biểu mẫu kết quả của lớp (.xlsx)</ActionButton>
      </div>
      <PageHelp id="cloresults"><p>Hệ thống đối chiếu điểm trên các câu đo CLO của từng sinh viên với ngưỡng đạt, rồi tổng hợp số lượt đạt của lớp để so với chỉ tiêu.</p>
      <ul><li><b>BM6a</b>: đặt kế hoạch (ngưỡng đạt, chỉ tiêu, bài nào được tính).</li><li><b>BM6b</b>: kết quả tổng hợp của lớp.</li><li><b>BM6c/6d</b>: bảng điểm làm minh chứng. Nút "Xuất bộ BM6" tải về các biểu mẫu này dạng Excel.</li></ul></PageHelp>
      {!r.has_data && <div className="alert amber">Lớp chưa có bài kiểm tra nào được phân tích – kết quả CĐR sẽ xuất hiện sau khi đồng bộ/nhập phiếu và phân tích.</div>}
      <Flow steps={[
        ['bm6a', '1. Kế hoạch đánh giá', course.data ? `${planned}/${course.data.clos.length} CLO đã lập kế hoạch` : 'Ngưỡng đạt, chỉ tiêu từng CLO', !!course.data && planned === course.data.clos.length],
        ['bm6b', '2. Kết quả cả lớp', cr.n_evaluated ? `Tỷ lệ đạt môn ${fmtPct(cr.achieved_pct)} / chỉ tiêu ${cr.target_pct}%` : 'Chưa có số liệu', r.has_data],
        ['bm6c', '3. Bảng điểm minh chứng', `${exams.length} bài kiểm tra đã phân tích`, r.has_data],
      ].map(([k, label, sub, done]) => ({ tab: true, label, sub, done, on: tab === k, onClick: () => setSp({ tab: k }, { replace: true }) }))} />
      {tab === 'bm6a' && <Card title="Bảng kế hoạch kiểm tra, đánh giá mức độ đạt cho từng CĐR môn học">
        <TableScroll label="Cuộn bảng kế hoạch đánh giá">
        <table className="tbl" aria-label="Kế hoạch đánh giá chuẩn đầu ra"><thead><tr><th>CLO</th><th>Nội dung chuẩn đầu ra</th><th>PLO (mức)</th><th>Bài đo CLO</th><th>Bài lấy minh chứng</th><th>Phương pháp</th><th>Chu kỳ</th><th className="num-c">Ngưỡng đạt</th><th className="num-c">Chỉ tiêu</th><th className="act">Thao tác</th></tr></thead>
          <tbody>{course.data?.clos.map(c => <tr key={c.id}><td className="nowrap"><b>{c.clo_code}</b></td><td className="text-cell">{c.description}</td>
            <td>{c.plos.map(p => `${p.program_code ? p.program_code + ' · ' : ''}${p.plo_code} (${p.level})`).join('; ')}</td><td>{c.plan?.assessments_text || '—'}</td><td>{EVID[c.plan?.evidence_type] || '—'}</td>
            <td>{c.plan?.method}</td><td>{c.plan?.cycle}</td><td className="num-c">{c.plan ? `${c.plan.pass_threshold_pct}% điểm tối đa` : '—'}</td><td className="num-c">{c.plan ? `${c.plan.target_pct}%` : '—'}</td>
            <td className="act"><button className="btn sm" onClick={() => setPlan({ clo: c, semester_id: cs.semester_id })}>Sửa</button></td></tr>)}</tbody></table>
        </TableScroll>
        <p className="muted mt">Chỉ tiêu mong muốn đạt CĐR môn học: <b>{course.data?.clo_target_pct}%</b>. Mỗi SV được tính “đạt” một CLO khi tổng điểm các câu hỏi thuộc CLO ≥ ngưỡng % điểm tối đa của các câu đó.</p>
      </Card>}
      {tab === 'bm6b' && <>
        <div className="stats">
          <Stat label="Số CLO" value={r.clos.length} sub={`${r.clos.filter(c => c.is_achieved).length} đạt`} />
          <Stat label="Lượt SV được đánh giá" value={cr.n_evaluated} sub={`${cr.n_achieved} lượt đạt`} />
          <Stat label="Tỷ lệ đạt CĐR môn học" value={fmtPct(cr.achieved_pct)} sub={`chỉ tiêu ${cr.target_pct}%`} tone={cr.is_achieved ? 'green' : 'red'} />
          <Stat label="Kết luận" value={cr.n_evaluated ? (cr.is_achieved ? 'Đạt' : 'Không đạt') : '—'} tone={cr.is_achieved ? 'green' : 'red'} />
        </div>
        <Card title="Tỷ lệ sinh viên đạt từng chuẩn đầu ra môn học (CLO), so với chỉ tiêu">
          <AttainmentChart xTitle="Chuẩn đầu ra môn học (CLO)" items={r.clos.filter(c => c.n_evaluated).map(c => ({ label: c.clo_code, k: c.n_achieved, n: c.n_evaluated, target: Number(c.target_pct) }))} />
        </Card>
        <Card title="Kết quả cả lớp theo từng chuẩn đầu ra môn học">
          <TableScroll label="Cuộn bảng kết quả của lớp">
          <table className="tbl" aria-label="Kết quả chuẩn đầu ra của lớp"><thead><tr><th>CLO</th><th>Nội dung chuẩn đầu ra</th><th>PLO</th><th>Minh chứng</th><th className="num-c">SV đạt</th><th className="num-c">SV được đánh giá</th><th className="num-c">Tỷ lệ đạt</th><th className="num-c">Chỉ tiêu</th><th className="c">Kết quả</th><th className="act">Chi tiết</th></tr></thead>
            <tbody>{r.clos.map(c => <tr key={c.clo_id}><td className="nowrap"><b>{c.clo_code}</b></td><td className="text-cell">{c.description}</td><td>{c.plos}</td><td>{EVID[c.evidence_type] || '—'}</td>
              <td className="num-c">{c.n_achieved ?? '—'}</td><td className="num-c">{c.n_evaluated ?? '—'}</td><td className="num-c"><b>{fmtPct(c.achieved_pct)}</b></td><td className="num-c">{c.target_pct}%</td>
              <td className="c"><Achieved ok={c.n_evaluated ? !!c.is_achieved : null} /></td>
              <td className="act"><button className="btn sm" disabled={!c.n_evaluated} onClick={() => setEvid(c)}>Minh chứng</button></td></tr>)}
              <tr className="total"><td colSpan={4}>KẾT QUẢ ĐẠT ĐƯỢC CĐR MÔN HỌC</td><td className="num-c">{cr.n_achieved}</td><td className="num-c">{cr.n_evaluated}</td><td className="num-c">{fmtPct(cr.achieved_pct)}</td><td className="num-c">{cr.target_pct}%</td><td className="c"><Achieved ok={cr.n_evaluated ? cr.is_achieved : null} /></td><td /></tr>
            </tbody></table>
          </TableScroll>
        </Card>
        {cs && <CloTrend courseId={cs.course_id} />}
        <ImprovementActions csId={id} clos={r.clos} />
      </>}
      {tab === 'bm6c' && <div className="grid2">
        <Card title="Bảng điểm minh chứng từng chuẩn đầu ra">
          <p className="muted small">Điểm từng SV trên các câu thuộc CLO theo từng bài kiểm tra, câu hỏi có DI thấp; ghi nhận xét và hành động cải tiến (xuất vào BM6b).</p>
          <table className="tbl compact"><thead><tr><th>CLO</th><th>Tỷ lệ đạt</th><th>Nhận xét</th><th /></tr></thead>
            <tbody>{r.clos.map(c => <tr key={c.clo_id}><td><b>{c.clo_code}</b></td><td>{c.n_evaluated ? <>{fmtPct(c.achieved_pct)} <Achieved ok={!!c.is_achieved} /></> : '—'}</td>
              <td>{c.analysis || c.improvement ? <Badge tone="green">Đã ghi</Badge> : <span className="muted small">chưa có</span>}</td>
              <td><button className="btn sm" disabled={!c.n_evaluated} onClick={() => setEvid(c)}>Xem minh chứng</button></td></tr>)}</tbody></table>
        </Card>
        <Card title="Bảng minh chứng riêng từng bài kiểm tra">
          <p className="muted small">Minh chứng từng CLO mà bài đó đo (kèm MSSV, họ tên).</p>
          {exams.length ? <div className="stack">{exams.map(x => <div key={x.id} className="row gap">
            <Link className="grow" to={`/exams/${x.id}?step=results`}>{x.exam_title}</Link><span className="muted small">{x.assessment_type === 'final' ? 'Cuối kỳ' : 'Quá trình'}</span>
            <ActionButton className="btn sm" onRun={() => api.download(`/api/reports/exams/${x.id}/bm6c.xlsx`, `BM6c_${x.exam_title}.xlsx`)}>⬇ Bảng minh chứng</ActionButton></div>)}</div>
            : <p className="muted">Chưa có bài kiểm tra nào được phân tích.</p>}
        </Card>
      </div>}
      {evid && <Evidence cs={id} clo={evid} onClose={() => { setEvid(null); res.reload() }} />}
      {plan && <PlanForm {...plan} onClose={() => setPlan(null)} onSaved={() => { setPlan(null); course.reload(); res.reload() }} />}
    </>
  )
}

function Evidence({ cs, clo, onClose }) {
  const { data, ...st } = useApi(`/api/class-sections/${cs}/clo-results/${clo.clo_id}/evidence`)
  const [n, setN] = useState({ analysis: clo.analysis || '', improvement: clo.improvement || '' })
  const exams = data ? [...new Map(data.evidence.map(e => [e.exam_id, e])).values()] : []
  return (
    <Modal title={`Minh chứng ${clo.clo_code}`} onClose={onClose} wide>
      <Loading {...st} />
      {data && <>
        <div className="grid2">
          {exams.map(ex => {
            const rows = data.evidence.filter(e => e.exam_id === ex.exam_id)
            const ok = rows.filter(e => e.is_achieved).length
            return <Card key={ex.exam_id} title={`${ex.exam_title} (${ex.assessment_type === 'final' ? 'Cuối kỳ' : 'Quá trình'})`}
              actions={<Badge tone="blue">{ok}/{rows.length} đạt · {(100 * ok / rows.length).toFixed(2)}%</Badge>}>
              <div className="scroll short"><table className="tbl compact"><thead><tr><th>TT</th><th>MSSV</th><th>Điểm câu hỏi</th><th>Tối đa</th><th>%</th><th /></tr></thead>
                <tbody>{rows.map((e, i) => <tr key={e.student_code}><td>{i + 1}</td><td>{e.student_code}</td><td>{Number(e.score_earned).toFixed(2)}</td><td>{Number(e.score_max).toFixed(2)}</td>
                  <td>{e.score_pct}</td><td className={e.is_achieved ? 'ok-t' : 'bad-t'}>{e.is_achieved ? '✓' : '✗'}</td></tr>)}</tbody></table></div>
            </Card>
          })}
        </div>
        <Card title="Câu hỏi đo CLO này (sắp theo DI tăng dần – câu kém lên đầu)">
          <table className="tbl compact"><thead><tr><th>Bài kiểm tra</th><th>Câu</th><th>Nội dung</th><th>Trọng số</th><th>p</th><th>DI</th><th>Phân loại</th></tr></thead>
            <tbody>{data.questions.map(q => <tr key={`${q.exam_title}-${q.question_id}`}><td>{q.exam_title}</td><td>{q.order_index}</td><td className="clip">{q.content}</td><td>{q.weight}</td>
              <td>{q.p_value}</td><td className={`num-c ${diClass(q.di_value)}`}>{q.di_value}</td><td>{q.classification}</td></tr>)}</tbody></table>
        </Card>
        <div className="grid2">
          <Field label="Đánh giá kết quả của số liệu tổng hợp"><textarea rows={4} value={n.analysis} onChange={e => setN({ ...n, analysis: e.target.value })} /></Field>
          <Field label="Những hành động cải tiến"><textarea rows={4} value={n.improvement} onChange={e => setN({ ...n, improvement: e.target.value })} /></Field>
        </div>
        <div className="row"><span className="grow" /><ActionButton className="btn primary" okMsg="Đã lưu nhận xét (sẽ có trong biểu mẫu xuất ra)"
          onRun={() => api.put(`/api/class-sections/${cs}/clo-results/${clo.clo_id}`, n)}>Lưu nhận xét</ActionButton></div>
      </>}
    </Modal>
  )
}

function PlanForm({ clo, semester_id, onClose, onSaved }) {
  const p = clo.plan || {}
  const initial = { assessments_text: p.assessments_text || '', evidence_type: p.evidence_type || 'final', method: p.method || 'Bài KT trắc nghiệm',
    cycle: p.cycle || '1 lần/HK', pass_threshold_pct: p.pass_threshold_pct ?? 60, target_pct: p.target_pct ?? 70 }
  const [f, setF] = useState(initial)
  const set = k => e => setF({ ...f, [k]: e.target.value })
  const validPct = value => String(value).trim() !== '' && Number.isFinite(Number(value)) && Number(value) >= 0 && Number(value) <= 100
  const passOk = validPct(f.pass_threshold_pct), targetOk = validPct(f.target_pct)
  const changed = Object.keys(initial).some(k => String(initial[k]) !== String(f[k]))
  const close = () => {
    if (!changed || window.confirm('Bỏ các thay đổi chưa lưu trong kế hoạch đánh giá?')) onClose()
  }
  return (
    <Modal title={`Kế hoạch đánh giá ${clo.clo_code}`} onClose={close}>
      <Field label="Các bài kiểm tra có CĐR"><input value={f.assessments_text} onChange={set('assessments_text')} /></Field>
      <Field label="Bài KT lấy minh chứng"><select value={f.evidence_type} onChange={set('evidence_type')}>
        {Object.entries(EVID).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></Field>
      <div className="grid2">
        <Field label="Phương pháp"><input value={f.method} onChange={set('method')} /></Field>
        <Field label="Chu kỳ"><input value={f.cycle} onChange={set('cycle')} /></Field>
        <Field label="Ngưỡng đạt của SV (% điểm tối đa)" hint={!passOk && 'Nhập một số từ 0 đến 100.'}><input type="number" min="0" max="100" step="0.01"
          required aria-invalid={!passOk} value={f.pass_threshold_pct} onChange={set('pass_threshold_pct')} /></Field>
        <Field label="Chỉ tiêu mong muốn (% SV đạt)" hint={!targetOk && 'Nhập một số từ 0 đến 100.'}><input type="number" min="0" max="100" step="0.01"
          required aria-invalid={!targetOk} value={f.target_pct} onChange={set('target_pct')} /></Field>
      </div>
      <p className="muted">Khi lưu, hệ thống tự phân tích lại các bài kiểm tra đã phân tích của môn trong học kỳ để kết quả CLO – PI – PLO áp dụng ngưỡng/chỉ tiêu mới.</p>
      <div className="row"><span className="grow" /><ActionButton className="btn primary"
        disabled={!passOk || !targetOk || !f.method.trim() || !f.cycle.trim()}
        confirm="Lưu kế hoạch và tính lại các bài đã phân tích của môn trong học kỳ này?"
        okMsg={r => `Đã lưu kế hoạch${r?.reanalyzed_exams ? ` · phân tích lại ${r.reanalyzed_exams} bài kiểm tra` : ''}`}
        onRun={async () => { const r = await api.put('/api/clo-plans', { ...f, clo_id: clo.id, semester_id, pass_threshold_pct: Number(f.pass_threshold_pct), target_pct: Number(f.target_pct) }); onSaved(); return r }}>Lưu</ActionButton></div>
    </Modal>
  )
}
