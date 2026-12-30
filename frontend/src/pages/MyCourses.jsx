import { Fragment, useMemo, useState } from 'react'
import { PageHelp } from '../components/Help'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { ActionButton, Badge, Card, Field, Loading, TableScroll } from '../components/ui'
import { useApi } from '../hooks'
import { MoodleCourses } from './Sections'
import { openMoodle, useMoodleBase } from '../moodle'

export default function MyCourses() {
  const secs = useApi('/api/class-sections')
  const courses = useApi('/api/courses').data
  const moodle = useMoodleBase()
  const [sem, setSem] = useState('')
  const sems = useMemo(() => [...new Map((secs.data || []).map(s => [s.semester_id, s.semester])).entries()], [secs.data])
  const groups = useMemo(() => {
    const m = new Map()
    for (const s of secs.data || []) {
      if (sem && String(s.semester_id) !== sem) continue
      if (!m.has(s.course_id)) m.set(s.course_id, { course_id: s.course_id, code: s.course_code, name: s.course_name, sections: [] })
      m.get(s.course_id).sections.push(s)
    }
    return [...m.values()]
  }, [secs.data, sem])
  const info = id => courses?.find(c => c.id === id)
  return <>
    <div className="page-h">
      <div><h1>Môn học của tôi</h1>
        <p className="muted">Các môn và lớp học phần bạn phụ trách. Bấm vào một lớp để tạo bài kiểm tra, xem điểm và kết quả của lớp đó. Bấm tên môn để xem đề cương.</p></div>
    </div>
    <PageHelp id="mycourses"><p>Đây là trang đầu tiên của giảng viên. Mỗi dòng màu hồng là một <b>môn</b> bạn dạy; bên dưới là các <b>lớp học phần</b> của môn đó.</p>
      <ul><li><b>Đề cương</b>: xem mục tiêu, chuẩn đầu ra và cách đánh giá của môn.</li>
        <li><b>+ Tạo bài kiểm tra</b>: soạn một đề cho cả môn; lúc đưa cho sinh viên bạn mới chọn lớp nào.</li>
        <li><b>Bấm vào một lớp</b>: làm việc với lớp đó: bài kiểm tra, điểm, ôn tập cho sinh viên còn yếu.</li></ul></PageHelp>
    <Loading {...secs} />
    <MoodleCourses onImported={secs.reload} />
    {secs.data?.length > 0 && <Card>
      <div className="toolbar in-card"><Field label="Học kỳ"><select value={sem} onChange={e => setSem(e.target.value)}>
        <option value="">Tất cả học kỳ</option>{sems.map(([id, n]) => <option key={id} value={id}>{n}</option>)}</select></Field></div>
      <TableScroll label="Cuộn bảng môn học và lớp học phần"><table className="tbl banded"><thead><tr><th className="w-stt">STT</th><th>Mã lớp học phần</th><th>Học kỳ</th><th className="num-c">Sinh viên</th><th className="num-c">Bài kiểm tra</th><th className="c">Moodle</th><th className="c">Thao tác</th></tr></thead>
        <tbody>{groups.map(g => { const c = info(g.course_id)
          const details = [g.code, c && `${c.credits} tín chỉ${c.course_structure ? ` ${c.course_structure}` : ''}`, c?.programs && `CTĐT ${c.programs}`].filter(Boolean).join(' · ')
          return <Fragment key={g.course_id}>
            <tr className="band-sem"><td colSpan={7}><div className="band-row"><div><Link to={`/courses/${g.course_id}`}>{g.name}</Link><small>{details}</small></div>
              <div className="course-actions"><Link className="btn sm primary" to={`/courses/${g.course_id}?new=1`}>+ Tạo bài kiểm tra</Link>
                <Link className="btn sm" to={`/courses/${g.course_id}?tab=syllabus`}>Đề cương</Link>
                <Link className="btn sm" to={`/courses/${g.course_id}?tab=results`}>Kết quả chuẩn đầu ra</Link>
                <ActionButton className="btn sm" title="Gắn các lớp với khóa học Moodle trùng mã lớp và cập nhật danh sách SV từ Moodle"
                  okMsg={r => r.sections.map(x => `${x.section_code}: ${x.status}${x.added_students ? `, +${x.added_students} SV` : ''}`).join(' · ')}
                  onRun={async () => { const r = await api.post(`/api/courses/${g.course_id}/moodle-sync-sections`); secs.reload(); return r }}>⟳ Cập nhật lớp từ Moodle</ActionButton></div></div></td></tr>
            {g.sections.map((s, i) => <tr key={s.id}><td className="w-stt">{i + 1}</td><td className="nowrap"><Link to={`/sections/${s.id}`}><b>{s.section_code}</b></Link></td><td className="c">{s.semester}</td>
              <td className="num-c">{s.n_students}</td><td className="num-c">{s.n_exams}</td>
              <td className="c">{s.moodle_course_id ? <a href={moodle && `${moodle}/course/view.php?id=${s.moodle_course_id}`} onClick={e => { e.preventDefault(); openMoodle(`/course/view.php?id=${s.moodle_course_id}`) }} title="Mở khóa học trên Moodle">Moodle #{s.moodle_course_id} ↗</a>
                : <Badge tone="amber">Chưa gắn Moodle</Badge>}</td>
              <td className="c"><Link className="btn sm" to={`/sections/${s.id}`} aria-label={`Mở lớp ${s.section_code}`}>Mở lớp</Link></td></tr>)}
          </Fragment> })}</tbody></table></TableScroll>
    </Card>}
    {secs.data?.length === 0 && <div className="alert">Bạn chưa được phân công lớp học phần nào. Quản trị viên tạo lớp và gán giảng viên, hoặc đưa khóa học từ Moodle vào ở khung bên trên.</div>}
  </>
}
