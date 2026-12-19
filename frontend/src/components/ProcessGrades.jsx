import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { MakeupGrade } from './ManualExam'
import { ActionButton, Card, Loading } from './ui'

export default function ProcessGrades({ sectionId, readOnly }) {
  const endpoint = `/api/class-sections/${sectionId}/process-grades`
  const st = useApi(endpoint)
  const data = st.data
  const savedWeights = data?.weights
  const [draft, setDraft] = useState({})
  const [makeup, setMakeup] = useState(null)
  const [finalExamId, setFinalExamId] = useState('')
  useEffect(() => {
    if (!savedWeights) return
    setDraft(Object.fromEntries(savedWeights.map(row => [row.exam_id, row.weight_pct])))
  }, [savedWeights])
  if (!data) return <Loading {...st} />

  const weights = data.components.filter(e => e.raw_max && Object.hasOwn(draft, e.id))
    .map(e => ({ exam_id: e.id, weight_pct: draft[e.id] }))
  const total = weights.reduce((sum, row) => sum + Math.round((Number(row.weight_pct) || 0) * 100), 0)
  const invalid = weights.some(row => !/^\d+(?:\.\d{1,2})?$/.test(row.weight_pct) || Number(row.weight_pct) <= 0 || Number(row.weight_pct) > 100)
  const changed = data.weights.length !== weights.length || weights.some(row =>
    !data.weights.some(saved => saved.exam_id === row.exam_id && Number(saved.weight_pct) === Number(row.weight_pct)))
  const active = data.weights.map(row => data.components.find(e => e.id === row.exam_id)).filter(Boolean)
  const finalExams = (data.final_exams || []).filter(e => Number(e.raw_max) > 0)
  const finalExam = finalExams.find(e => String(e.id) === finalExamId) || (finalExams.length === 1 ? finalExams[0] : null)
  const preview = data.weights.length < data.minimum_components
  let saveHint = 'Chọn các đầu điểm thành phần rồi nhập tỷ trọng cho từng bài.'
  if (readOnly) saveHint = 'Giảng viên phụ trách lớp có thể chỉnh và lưu tỷ trọng.'
  else if (!weights.length && changed) saveHint = 'Lưu để xóa tỷ trọng đã thiết lập.'
  else if (invalid) saveHint = 'Nhập tỷ trọng lớn hơn 0% và tối đa 100% cho mỗi bài đã chọn, với tối đa hai chữ số thập phân.'
  else if (weights.length > 0 && total !== 10000) saveHint = 'Điều chỉnh để tổng tỷ trọng của các bài đã chọn bằng 100%.'
  else if (changed) saveHint = 'Có thể lưu để cập nhật bảng điểm bên dưới.'
  else if (weights.length > 0) saveHint = 'Đang hiển thị tỷ trọng đã lưu.'
  const toggle = (id, checked) => setDraft(current => {
    const next = { ...current }
    if (checked) next[id] = ''
    else delete next[id]
    return next
  })
  return <div className="stack">
    <Card title="Xuất bảng điểm">
      <div className="row gap wrap">
        <ActionButton className="btn" disabled={changed || !data.weights.length || !!data.unavailable_exam_ids.length}
          onRun={() => api.download(`${endpoint}.xlsx`, 'Diem_qua_trinh.xlsx')}>Xuất điểm quá trình</ActionButton>
        {finalExams.length > 1 && <select aria-label="Bài cuối kỳ" value={finalExamId} onChange={e => setFinalExamId(e.target.value)}>
          <option value="">Chọn bài cuối kỳ</option>
          {finalExams.map(e => <option key={e.id} value={e.id}>{e.exam_title} · #{e.id}</option>)}
        </select>}
        <ActionButton className="btn" disabled={!finalExam} title={finalExam?.exam_title}
          onRun={() => api.download(`/api/class-sections/${sectionId}/final-grades/${finalExam.id}.xlsx`, 'Diem_cuoi_ky.xlsx')}>
          Xuất điểm cuối kỳ
        </ActionButton>
      </div>
      {(changed || !data.weights.length || data.unavailable_exam_ids.length > 0) &&
        <p className="muted small mt">Lưu tỷ trọng hợp lệ để xuất điểm quá trình.</p>}
      {finalExams.length <= 1 && <p className="muted small mt">{finalExam?.exam_title || 'Lớp chưa có bài cuối kỳ đã thiết lập thang điểm.'}</p>}
    </Card>
    <Card title="Tỷ trọng điểm quá trình">
      <p>Chọn các bài kiểm tra, thuyết trình hoặc bài tập dùng để tính điểm quá trình. Nhập tỷ trọng của từng bài rồi lưu để xem kết quả.</p>
      <p className="muted small">Tổng tỷ trọng trong phần quá trình phải bằng 100%. Ví dụ, hai bài chiếm 20% và 30% điểm học phần, với phần quá trình chiếm 50%, thì nhập 40% và 60%. Nếu đã có một đầu điểm tổng hợp, tránh chọn cùng các bài đã dùng để tính đầu điểm đó.</p>
      {data.syllabus?.assessments.length ? <details className="mb">
        <summary>Đối chiếu đề cương đã duyệt · phiên bản {data.syllabus.version_no}</summary>
        <div className="grid-wrap mt"><table className="tbl">
          <thead><tr><th>Thành phần theo đề cương</th><th>Phương pháp</th><th className="w-s num-c">% học phần</th></tr></thead>
          <tbody>{data.syllabus.assessments.map(item => <tr key={item.id}>
            <td>{item.code} · {item.name}</td><td>{item.method || '—'}</td><td className="num-c">{item.weight_pct}%</td>
          </tr>)}</tbody>
        </table></div>
      </details> : <p className="muted small">Chưa có bảng tỷ trọng từ đề cương đã duyệt áp dụng cho lớp. Đối chiếu đề cương được ban hành trước khi nhập.</p>}
      {data.unavailable_exam_ids.length > 0 && <p className="alert amber">Có đầu điểm đã bị xóa hoặc thiếu cấu trúc điểm. Hãy chỉnh và lưu lại tỷ trọng để tính điểm.</p>}
      {data.components.length ? <div className="grid-wrap"><table className="tbl">
        <thead><tr><th className="check-cell">Chọn</th><th>Đầu điểm</th><th className="w-m num-c heading-wrap">% trong điểm quá trình</th></tr></thead>
        <tbody>{data.components.map(e => {
          const selected = Object.hasOwn(draft, e.id)
          return <tr key={e.id} className={selected ? 'sel' : ''}>
          <td className="check-cell"><input type="checkbox" aria-label={`Chọn ${e.exam_title}`} checked={selected}
            disabled={readOnly || !e.raw_max} onChange={ev => toggle(e.id, ev.target.checked)} /></td>
          <td><Link to={`/exams/${e.id}`}>{e.exam_title}</Link>{!e.raw_max && <div className="muted small">Chưa có cấu trúc điểm</div>}</td>
          <td className="num-c"><input className="num" type="number" min="0" max="100" step="0.01" aria-label={`Tỷ trọng ${e.exam_title}`}
            disabled={readOnly || !e.raw_max || !selected} placeholder={selected ? 'Nhập %' : '—'} value={draft[e.id] ?? ''}
            onChange={ev => {
              const value = ev.target.value
              setDraft(current => ({ ...current, [e.id]: value }))
            }} /></td>
        </tr>})}</tbody>
      </table></div> : <p className="muted">Lớp chưa có đầu điểm quá trình để tổng hợp.</p>}
      <div className="row gap wrap mt">
        <b>Đã chọn {weights.length} bài · Tổng tỷ trọng {total / 100}%</b>
        {!readOnly && <ActionButton className="btn primary" disabled={!changed || invalid || (weights.length > 0 && total !== 10000)}
          confirm={!weights.length ? 'Xóa bảng tỷ trọng điểm quá trình đã lưu?' : undefined}
          okMsg="Đã lưu tỷ trọng điểm quá trình" onRun={async () => st.setData(await api.put(endpoint, { weights }))}>Lưu tỷ trọng</ActionButton>}
      </div>
      <p className="muted small mt" role="status">{saveHint}</p>
    </Card>
    {!data.students.length && <Card title="Kết quả điểm quá trình">
      <p className="muted">{data.unavailable_exam_ids.length ? 'Cần cập nhật tỷ trọng đã lưu để xem kết quả.' : data.weights.length
        ? 'Lớp chưa có sinh viên đang học để hiển thị kết quả.' : 'Bảng điểm sẽ xuất hiện tại đây sau khi lưu tỷ trọng hợp lệ.'}</p>
    </Card>}
    {data.students.length > 0 && <Card title={preview ? 'Xem trước điểm quá trình' : 'Điểm quá trình trên thang 10'}>
      {changed && <p className="alert amber">Bảng đang hiển thị kết quả theo tỷ trọng đã lưu. Lưu thay đổi để cập nhật điểm.</p>}
      {preview && <p className="alert amber">Mới chọn {data.weights.length} đầu điểm. Lớp này cần ít nhất {data.minimum_components} lần đánh giá quá trình.</p>}
      <p className="muted small">Hệ thống quy từng đầu điểm về thang 10. Khi còn bài vắng hoặc chưa có điểm, kết quả tạm tính chia tổng điểm có trọng số cho tổng tỷ trọng của các bài đã có điểm.</p>
      <div className="grid-wrap"><table className="tbl">
        <thead><tr><th className="w-s">MSSV</th><th className="name-cell">Họ tên</th>
          {active.map(e => <th key={e.id} className="w-m num-c heading-wrap">{e.exam_title}</th>)}
          <th className="w-m num-c heading-wrap">Điểm quá trình</th></tr></thead>
        <tbody>{data.students.map(s => {
          const grades = Object.values(s.scores)
          const absent = grades.filter(g => g.status === 'absent').length
          const missing = grades.filter(g => g.status !== 'absent' && g.score === null).length
          const incomplete = [absent > 0 && `Vắng ${absent} bài`, missing > 0 && `Thiếu điểm ${missing} bài`].filter(Boolean).join(' · ')
          const notes = active.filter(e => s.scores[e.id].grading_note || s.scores[e.id].is_makeup)
          const score = s.process_score ?? s.provisional_score
          return <tr key={s.id}><td className="nowrap">{s.student_code}</td><td>{s.full_name}</td>{active.map(e => {
            const grade = s.scores[e.id]
            const canMakeup = !readOnly && e.exam_type === 'manual' && !e.rubric_id && (grade.status === 'absent' || grade.is_makeup)
            return <td key={e.id} className="num-c">
              {grade.status === 'absent' ? 'Vắng' : grade.score === null ? 'Chưa có điểm' : grade.score.toFixed(2)}
              {canMakeup && <div><button type="button" className="btn sm ghost" onClick={() => setMakeup({ exam: e,
                student: { student_id: s.id, student_code: s.student_code, full_name: s.full_name, grading_note: grade.grading_note } })}>
                {grade.is_makeup ? 'Sửa điểm bù' : 'Nhập điểm bù'}</button></div>}
            </td>
          })}<td className="c heading-wrap"><b>{score == null ? 'Chưa có đầu điểm' : score.toFixed(1)}</b>
            {s.provisional_score != null && <div className="small muted">Tạm tính · {s.graded_weight_pct}% tỷ trọng</div>}
            {incomplete && <div className="small muted">{incomplete}</div>}
            {notes.length > 0 && <details className="small"><summary>Ghi chú ({notes.length})</summary>
              {notes.map(e => {
                const grade = s.scores[e.id]
                return <div key={e.id}>{e.exam_title} · {grade.is_makeup ? 'Làm bù' : ''}{grade.is_makeup && grade.grading_note ? ' · ' : ''}{grade.grading_note}</div>
              })}</details>}
          </td></tr>
        })}</tbody>
      </table></div>
    </Card>}
    {makeup && <MakeupGrade exam={makeup.exam} student={makeup.student} onClose={() => setMakeup(null)}
      onSaved={async () => {
        const saved = await api.get(endpoint)
        st.setData(current => ({ ...saved, weights: current.weights }))
        setMakeup(null)
      }} />}
  </div>
}
