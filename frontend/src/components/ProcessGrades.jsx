import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { ActionButton, Card, Loading } from './ui'

export default function ProcessGrades({ sectionId, readOnly }) {
  const endpoint = `/api/class-sections/${sectionId}/process-grades`
  const st = useApi(endpoint)
  const data = st.data
  const [draft, setDraft] = useState({})
  useEffect(() => {
    if (!data) return
    setDraft(Object.fromEntries(data.weights.map(row => [row.exam_id, row.weight_pct])))
  }, [data])
  if (!data) return <Loading {...st} />

  const weights = data.components.filter(e => e.raw_max && Object.hasOwn(draft, e.id))
    .map(e => ({ exam_id: e.id, weight_pct: draft[e.id] }))
  const total = weights.reduce((sum, row) => sum + Math.round(Number(row.weight_pct) * 100), 0)
  const invalid = weights.some(row => !/^\d+(?:\.\d{1,2})?$/.test(row.weight_pct) || Number(row.weight_pct) <= 0)
  const changed = data.weights.length !== weights.length || weights.some(row =>
    !data.weights.some(saved => saved.exam_id === row.exam_id && Number(saved.weight_pct) === Number(row.weight_pct)))
  const active = data.weights.map(row => data.components.find(e => e.id === row.exam_id)).filter(Boolean)
  const preview = data.weights.length < data.minimum_components
  const toggle = (id, checked) => setDraft(current => {
    const next = { ...current }
    if (checked) next[id] = ''
    else delete next[id]
    return next
  })
  return <div className="stack">
    <Card title="Tỷ trọng điểm quá trình">
      <p>Chọn các bài thuộc phần quá trình. Nếu đề cương ghi tỷ lệ trên toàn học phần, lấy tỷ lệ của từng bài chia cho tổng tỷ lệ của phần quá trình rồi nhân 100.</p>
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
        <tbody>{data.components.map(e => <tr key={e.id}>
          <td className="check-cell"><input type="checkbox" aria-label={`Chọn ${e.exam_title}`} checked={Object.hasOwn(draft, e.id)}
            disabled={readOnly || !e.raw_max} onChange={ev => toggle(e.id, ev.target.checked)} /></td>
          <td><Link to={`/exams/${e.id}`}>{e.exam_title}</Link></td>
          <td className="num-c"><input className="num" type="number" min="0" max="100" step="0.01" aria-label={`Tỷ trọng ${e.exam_title}`}
            disabled={readOnly || !e.raw_max || !Object.hasOwn(draft, e.id)} value={draft[e.id] ?? ''} onChange={ev => setDraft({ ...draft, [e.id]: ev.target.value })} /></td>
        </tr>)}</tbody>
      </table></div> : <p className="muted">Lớp chưa có đầu điểm quá trình để tổng hợp.</p>}
      <div className="row gap wrap mt">
        <b>Tổng tỷ trọng {total / 100}%</b>
        {!readOnly && <ActionButton className="btn primary" disabled={!changed || invalid || (weights.length > 0 && total !== 10000)}
          confirm={!weights.length ? 'Xóa bảng tỷ trọng điểm quá trình đã lưu?' : undefined}
          okMsg="Đã lưu tỷ trọng điểm quá trình" onRun={async () => st.setData(await api.put(endpoint, { weights }))}>Lưu tỷ trọng</ActionButton>}
      </div>
    </Card>
    {data.students.length > 0 && <Card title={preview ? 'Xem trước điểm quá trình' : 'Điểm quá trình trên thang 10'}>
      {preview && <p className="alert amber">Mới chọn {data.weights.length} đầu điểm. Lớp này cần ít nhất {data.minimum_components} lần đánh giá quá trình.</p>}
      <p className="muted small">Hệ thống quy từng đầu điểm về thang 10 trước khi nhân tỷ trọng. Sinh viên vắng hoặc còn thiếu điểm sẽ hiện Chưa đủ điểm.</p>
      <div className="grid-wrap"><table className="tbl">
        <thead><tr><th className="w-s">MSSV</th><th className="name-cell">Họ tên</th>
          {active.map(e => <th key={e.id} className="w-m num-c heading-wrap">{e.exam_title}</th>)}
          <th className="w-m num-c heading-wrap">Điểm quá trình</th></tr></thead>
        <tbody>{data.students.map(s => <tr key={s.id}><td className="nowrap">{s.student_code}</td><td>{s.full_name}</td>{active.map(e => {
          const grade = s.scores[e.id]
          return <td key={e.id} className="num-c">{grade.status === 'absent' ? 'Vắng' : grade.score === null ? 'Chưa có điểm' : grade.score.toFixed(2)}</td>
        })}<td className="num-c"><b>{s.process_score === null ? 'Chưa đủ điểm' : s.process_score.toFixed(1)}</b></td></tr>)}</tbody>
      </table></div>
    </Card>}
  </div>
}
