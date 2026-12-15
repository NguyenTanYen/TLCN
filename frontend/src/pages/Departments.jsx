import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { ActionButton, Badge, Card, Field, Loading, Modal, Stat } from '../components/ui'
import { useApi } from '../hooks'
import ExcelImport from '../components/ExcelImport'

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

function DepartmentSelect({ items, value, onChange, label, required = false, disabled = false }) {
  return <select aria-label={label} value={value ?? ''} onChange={e => onChange(e.target.value ? Number(e.target.value) : null)} required={required} disabled={disabled}>
    <option value="">{required ? 'Chọn bộ môn' : 'Chưa gán'}</option>
    {items.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
  </select>
}

export function DepartmentAdmin() {
  const departments = useApi('/api/departments')
  const heads = useApi('/api/departments/heads')
  const courses = useApi('/api/departments/courses')
  const items = departments.data || []
  const [name, setName] = useState('')
  const [newHead, setNewHead] = useState({ username: '', full_name: '', department_id: null })
  const [secret, setSecret] = useState(null)
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState('')
  const [courseScope, setCourseScope] = useState(null)
  const [editingHead, setEditingHead] = useState(null)
  const [saving, setSaving] = useState(false)
  const course = courses.data?.find(c => String(c.id) === selected)
  const options = (courses.data || []).filter(c => `${c.course_code} ${c.course_name}`.toLowerCase().includes(query.trim().toLowerCase()))

  const departmentName = id => items.find(d => d.id === id)?.name || 'Chưa gán'
  return <>
    <div className="page-h"><div><h1>Bộ môn và phân quyền</h1></div>
      <div className="row gap wrap">
        <ExcelImport scope="departments" onApplied={() => { setSelected(''); departments.reload(); heads.reload(); courses.reload() }} />
        <Link className="btn" to="/lecturers">Hồ sơ giảng viên</Link>
      </div>
    </div>
    {[departments, heads, courses].map((state, i) => <Loading key={i} {...state} />)}
    <Card title="Danh mục bộ môn">
      <p>{items.map(d => d.name).join(' · ')}</p>
      <div className="row gap wrap">
        <input aria-label="Tên bộ môn" placeholder="Tên bộ môn mới" value={name} onChange={e => setName(e.target.value)} maxLength={150} />
        <ActionButton className="btn" disabled={name.trim().length < 2} okMsg="Đã thêm bộ môn" onRun={async () => {
          await api.post('/api/departments', { name }); setName(''); departments.reload()
        }}>Thêm bộ môn</ActionButton>
      </div>
    </Card>
    <Card title="Bộ môn quản lý học phần">
      <p className="muted small">Phân công này xác định bộ môn được xem tổng hợp các lớp của học phần.</p>
      <div className="row gap wrap">
        <Field label="Tìm học phần"><input disabled={saving} value={query} onChange={e => { setQuery(e.target.value); setSelected('') }} /></Field>
        <Field label="Học phần"><select disabled={saving} value={selected} onChange={e => {
          const id = e.target.value
          setSelected(id)
          setCourseScope(courses.data?.find(c => String(c.id) === id)?.department_id ?? null)
        }}><option value="">Chọn học phần</option>
          {options.map(c => <option key={c.id} value={c.id}>{c.course_code} · {c.course_name}</option>)}</select></Field>
        {course && <Field label="Bộ môn quản lý"><DepartmentSelect label="Bộ môn quản lý học phần" items={items} value={courseScope} onChange={setCourseScope} disabled={saving} /></Field>}
      </div>
      {course && <ActionButton key={`${course.id}-${courseScope}`} className="btn" disabled={courseScope === course.department_id}
        confirm={`Lưu bộ môn của ${course.course_code}: ${departmentName(course.department_id)} → ${departmentName(courseScope)}?`}
        okMsg="Đã lưu bộ môn quản lý học phần" onRun={async () => {
          setSaving(true)
          try {
            await api.put(`/api/departments/courses/${course.id}`, { department_id: courseScope })
            await courses.reload()
          } finally { setSaving(false) }
        }}>Lưu phân công học phần</ActionButton>}
    </Card>
    <Card title="Tài khoản Trưởng bộ môn">
      <div className="row gap wrap">
        <Field label="Tên đăng nhập"><input value={newHead.username} onChange={e => setNewHead({ ...newHead, username: e.target.value })} /></Field>
        <Field label="Họ tên"><input value={newHead.full_name} onChange={e => setNewHead({ ...newHead, full_name: e.target.value })} /></Field>
        <Field label="Bộ môn"><DepartmentSelect label="Bộ môn của Trưởng bộ môn mới" items={items} value={newHead.department_id} required
          onChange={department_id => setNewHead({ ...newHead, department_id })} /></Field>
        <ActionButton className="btn primary" disabled={!newHead.department_id || !newHead.username.trim() || !newHead.full_name.trim()}
          onRun={async () => {
            setSecret(await api.post('/api/departments/heads', newHead))
            setNewHead({ username: '', full_name: '', department_id: null })
            heads.reload()
          }}>Tạo tài khoản</ActionButton>
      </div>
      {!!heads.data?.length && <div className="scroll mt"><table className="tbl compact"><thead><tr><th>Tài khoản</th><th>Bộ môn phụ trách</th><th>Trạng thái</th><th>Thao tác</th></tr></thead>
        <tbody>{heads.data.map(h => <tr key={h.id}><td><b>{h.full_name}</b><div className="small muted">{h.username}</div></td>
          <td>{departmentName(h.department_id)}</td>
          <td><Badge tone={h.is_active ? 'green' : 'gray'}>{h.is_active ? 'Đang hoạt động' : 'Đã khóa'}</Badge></td>
          <td><button type="button" className="btn sm" disabled={saving} onClick={() => setEditingHead({ original: h, department_id: h.department_id, is_active: !!h.is_active })}>Sửa quyền</button></td></tr>)}</tbody>
      </table></div>}
    </Card>
    {editingHead && <Modal title={`Sửa quyền · ${editingHead.original.username}`} onClose={() => setEditingHead(null)} busy={saving}>
      <Field label="Bộ môn phụ trách"><DepartmentSelect label="Bộ môn phụ trách" items={items} value={editingHead.department_id} required
        disabled={saving} onChange={department_id => setEditingHead({ ...editingHead, department_id })} /></Field>
      <label className="row gap check"><input type="checkbox" checked={editingHead.is_active} disabled={saving}
        onChange={e => setEditingHead({ ...editingHead, is_active: e.target.checked })} /> Cho phép đăng nhập</label>
      <ActionButton key={`${editingHead.department_id}-${editingHead.is_active}`} className="btn primary mt"
        disabled={!editingHead.department_id || (editingHead.department_id === editingHead.original.department_id &&
          editingHead.is_active === !!editingHead.original.is_active)}
        confirm={`Áp dụng cho ${editingHead.original.username}: ${departmentName(editingHead.department_id)}, ${editingHead.is_active ? 'được đăng nhập' : 'khóa đăng nhập'}?`}
        okMsg="Đã lưu quyền Trưởng bộ môn" onRun={async () => {
          const { original, department_id, is_active } = editingHead
          setSaving(true)
          try {
            await api.put(`/api/departments/heads/${original.id}`, { department_id, is_active })
            await heads.reload()
            setEditingHead(null)
          } finally { setSaving(false) }
        }}>Lưu quyền</ActionButton>
    </Modal>}
    {secret && <Modal title="Tài khoản Trưởng bộ môn mới" onClose={() => setSecret(null)}>
      <p>Mật khẩu tạm chỉ hiện một lần. Gửi riêng cho người được phân công.</p>
      <pre>{`Tên đăng nhập: ${secret.username}\nMật khẩu tạm: ${secret.password}`}</pre>
    </Modal>}
  </>
}
