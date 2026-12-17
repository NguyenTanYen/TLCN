import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Badge, Card, Loading, Stat } from '../components/ui'
import { useApi } from '../hooks'

export function DepartmentOverview() {
  const overview = useApi('/api/departments/overview')
  const [semester, setSemester] = useState('')
  const d = overview.data
  if (!d) return <Loading {...overview} />
  const sections = d.sections.filter(s => !semester || s.semester === semester)
  const analyzed = sections.reduce((sum, row) => sum + row.n_analyzed, 0)
  const published = sections.reduce((sum, row) => sum + row.n_published, 0)
  return <>
    <div className="page-h"><div><h1>Tổng quan bộ môn</h1><p className="muted">{d.department}</p></div></div>
    <div className="stats department-stats">
      <Stat label={semester ? 'Học phần có lớp' : 'Học phần'} value={semester ? new Set(sections.map(s => s.course_code)).size : d.n_courses} />
      <Stat label="Lớp học phần" value={sections.length} />
      <Stat label="Bài đã phân tích" value={analyzed} />
      <Stat label="Bài đã công bố lên Moodle" value={published} />
    </div>
    <Card title="Tiến độ theo lớp học phần" actions={<select aria-label="Học kỳ" value={semester} onChange={e => setSemester(e.target.value)}>
      <option value="">Tất cả học kỳ</option>
      {[...new Set(d.sections.map(s => s.semester))].map(s => <option key={s}>{s}</option>)}
    </select>}>
      {d.sections.length === 0 ? <p className="muted">Chưa có lớp thuộc các học phần được giao cho bộ môn.</p> :
        <div className="scroll"><table className="tbl compact department-progress" role="table">
          <thead><tr><th>Lớp và học phần</th><th>Giảng viên</th><th>Tiến độ</th><th>CLO</th><th>Cải tiến đang mở</th></tr></thead>
          <tbody role="rowgroup">{sections.map(s => <tr key={s.id} role="row"><td role="cell"><b>{s.section_code}</b><br />{s.course_code} · {s.course_name}</td>
            <td data-label="Giảng viên" role="cell">{s.lecturer}<div className="small muted">{s.semester}</div></td>
            <td data-label="Tiến độ" role="cell"><Badge tone={s.moodle_linked ? 'green' : 'amber'}>{s.moodle_linked ? 'Đã gắn Moodle' : 'Chưa gắn Moodle'}</Badge>
              <div className="small">{s.n_analyzed}/{s.n_exams} phân tích</div><div className="small">{s.n_published}/{s.n_exams} công bố</div></td>
            <td data-label="CLO" role="cell">{s.clos.length ? <details><summary>{s.n_clo_below}/{s.clos.length} dưới chỉ tiêu</summary>
              {s.clos.map(c => <div key={c.clo_code}>{c.clo_code} · {c.n_achieved}/{c.n_evaluated} đạt ({Number(c.achieved_pct)}%), chỉ tiêu {Number(c.target_pct)}%</div>)}
            </details> : 'Chưa có số liệu'}</td><td data-label="Cải tiến đang mở" role="cell">{s.n_improvements_open}</td></tr>)}</tbody>
        </table></div>}
    </Card>
  </>
}
