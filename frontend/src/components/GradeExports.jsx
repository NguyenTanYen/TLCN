import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { ActionButton, Loading } from './ui'

export default function GradeExports({ sectionId }) {
  const report = useApi(`/api/class-sections/${sectionId}/process-grades`)
  return <GradeTools sectionId={sectionId} data={report.data} report={report} />
}

export function GradeTools({ sectionId, data, report, process = false, changed = false }) {
  const path = `/sections/${sectionId}?tab=`
  return <div className="class-tools">
    <nav aria-label="Sinh viên và điểm">
      <Link to={path + 'students'} aria-current={!process ? 'page' : undefined}>Danh sách lớp</Link>
      <Link to={path + 'process-grades'} aria-current={process ? 'page' : undefined}>Điểm quá trình</Link>
    </nav>
    {data ? <Downloads sectionId={sectionId} data={data} changed={changed} /> : <Loading {...report} />}
  </div>
}

function Downloads({ sectionId, data, changed }) {
  const endpoint = `/api/class-sections/${sectionId}`
  const [finalExamId, setFinalExamId] = useState('')
  const { weights, unavailable_exam_ids: unavailableIds, final_exams: exams } = data
  const reason = changed ? 'Lưu tỷ trọng trước khi xuất điểm' : !weights.length ? 'Chưa thiết lập tỷ trọng' : unavailableIds.length ? 'Có bài chưa đủ dữ liệu để xuất điểm' : ''
  const finals = exams.filter(exam => Number(exam.raw_max) > 0)
  const final = finals.length === 1 ? finals[0] : finals.find(exam => String(exam.id) === finalExamId)

  return (
    <div className="row gap wrap grade-export-actions">
      <ActionButton className="btn sm" disabled={!!reason} title={reason || 'Tải bảng điểm quá trình (.xlsx)'}
        onRun={() => api.download(`${endpoint}/process-grades.xlsx`, 'Diem_qua_trinh.xlsx')}>
        Xuất điểm quá trình
      </ActionButton>
      {finals.length > 1 && <select aria-label="Bài cuối kỳ" value={finalExamId} onChange={event => setFinalExamId(event.target.value)}>
        <option value="">Chọn bài cuối kỳ</option>
        {finals.map(exam => <option key={exam.id} value={exam.id}>{exam.exam_title} · #{exam.id}</option>)}
      </select>}
      <ActionButton className="btn sm" disabled={!final} title={final?.exam_title || (finals.length ? 'Chọn bài cuối kỳ' : 'Chưa có bài cuối kỳ đủ điều kiện')}
        onRun={() => api.download(`${endpoint}/final-grades/${final.id}.xlsx`, 'Diem_cuoi_ky.xlsx')}>
        Xuất điểm cuối kỳ
      </ActionButton>
    </div>
  )
}
