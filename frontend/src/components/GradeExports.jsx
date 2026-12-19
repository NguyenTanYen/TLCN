import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { ActionButton, Card, Loading } from './ui'

export default function GradeExports({ sectionId }) {
  const endpoint = `/api/class-sections/${sectionId}`
  const report = useApi(`${endpoint}/process-grades`)
  const [finalExamId, setFinalExamId] = useState('')
  if (!report.data) return <Loading {...report} />

  const { weights, unavailable_exam_ids: unavailableIds, final_exams: exams } = report.data
  const canExportProcess = weights.length > 0 && unavailableIds.length === 0
  const finals = exams.filter(exam => Number(exam.raw_max) > 0)
  const final = finals.length === 1 ? finals[0] : finals.find(exam => String(exam.id) === finalExamId)

  return <Card title="Xuất bảng điểm">
    <div className="row gap wrap grade-export-actions">
      <ActionButton className="btn" disabled={!canExportProcess}
        onRun={() => api.download(`${endpoint}/process-grades.xlsx`, 'Diem_qua_trinh.xlsx')}>
        Xuất điểm quá trình
      </ActionButton>
      {finals.length > 1 && <select aria-label="Bài cuối kỳ" value={finalExamId} onChange={event => setFinalExamId(event.target.value)}>
        <option value="">Chọn bài cuối kỳ</option>
        {finals.map(exam => <option key={exam.id} value={exam.id}>{exam.exam_title} · #{exam.id}</option>)}
      </select>}
      <ActionButton className="btn" disabled={!final}
        onRun={() => api.download(`${endpoint}/final-grades/${final.id}.xlsx`, 'Diem_cuoi_ky.xlsx')}>
        Xuất điểm cuối kỳ
      </ActionButton>
    </div>
    {!canExportProcess && <p className="muted small mt">
      Cần lưu tỷ trọng hợp lệ trong mục <Link to={`/sections/${sectionId}?tab=process-grades`}>Điểm quá trình</Link> để xuất file.
    </p>}
    {finals.length <= 1 && <p className="muted small mt">{final?.exam_title || 'Lớp chưa có bài cuối kỳ đã thiết lập thang điểm.'}</p>}
  </Card>
}
