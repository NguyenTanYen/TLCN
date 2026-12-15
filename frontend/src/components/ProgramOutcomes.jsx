import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { ActionButton, Card, FileButton, Loading, Modal, fold } from './ui'

export default function ProgramOutcomes({ program, onApplied }) {
  const url = `/api/programs/${program.id}/outcomes-review`
  const review = useApi(url)
  const [filter, setFilter] = useState('')
  const [gap, setGap] = useState('all')
  const [showImport, setShowImport] = useState(false)
  const courses = review.data || []
  const matches = courses.filter(c => fold(`${c.course_code} ${c.course_name}`).includes(fold(filter.trim())) &&
    (gap === 'all' || (gap === 'clos' && !c.clos) || (gap === 'pis' && c.linked_pis < c.pis) ||
      (gap === 'questions' && !c.questions)))
  return <Card title="Rà soát CLO, PI và câu hỏi" actions={<div className="row gap wrap">
    <ActionButton className="btn sm" onRun={() => api.download(url + '.xlsx', `${program.code}_CLO_PI.xlsx`)}>Tải bảng rà soát Excel</ActionButton>
    <button type="button" className="btn sm primary" onClick={() => setShowImport(true)}>Nhập CLO và ánh xạ PI</button>
  </div>}>
    <Loading {...review} />
    {review.data && <>
      <p className="small muted">{courses.length} học phần · {courses.filter(c => !c.clos).length} chưa có CLO · {courses.reduce((total, c) => total + c.pis - c.linked_pis, 0)} dòng PI chưa gắn · {courses.filter(c => !c.questions).length} học phần chưa có câu hỏi</p>
      <div className="row gap wrap mb">
        <input aria-label="Tìm học phần" placeholder="Tìm theo mã hoặc tên học phần" value={filter} onChange={e => setFilter(e.target.value)} />
        <select aria-label="Lọc dữ liệu còn thiếu" value={gap} onChange={e => setGap(e.target.value)}>
          <option value="all">Tất cả học phần</option><option value="clos">Chưa có CLO</option>
          <option value="pis">Còn PI chưa gắn CLO</option><option value="questions">Chưa có câu hỏi</option>
        </select>
      </div>
      {matches.length ? <div className="scroll tall"><table className="tbl compact">
        <thead><tr><th>Học phần</th><th>Đơn vị quản lý</th><th>Đề cương đối chiếu</th><th>CLO đã lưu</th><th>PI đã gắn / được giao</th><th>Câu đã gắn CLO và Bloom / tổng</th></tr></thead>
        <tbody>{matches.map(c => <tr key={c.id}>
          <td><Link to={`/courses/${c.id}?tab=syllabus`}>{c.course_code} · {c.course_name}</Link></td>
          <td>{c.managing_unit || '—'}</td><td className="small">{c.source_file ? `${c.source_file} · ${c.source_clos} CLO` : 'Chưa có trong bộ tài liệu'}</td>
          <td>{c.clos}</td><td>{c.pis ? `${c.linked_pis}/${c.pis}` : 'Chưa giao PI'}</td><td>{c.tagged_questions}/{c.questions}</td>
        </tr>)}</tbody>
      </table></div> : <p className="muted">Không có học phần phù hợp.</p>}
    </>}
    {showImport && <ImportApproved url={url} program={program} onClose={() => setShowImport(false)}
      onApplied={() => { review.reload(); onApplied() }} />}
  </Card>
}

function ImportApproved({ url, program, onClose, onApplied }) {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const run = async (selected, dryRun) => {
    setBusy(true)
    setError('')
    try {
      const result = await api.upload(url + `/import?dry_run=${dryRun}`, selected)
      setPreview(result)
      if (result.applied) onApplied()
    } catch (e) {
      setPreview(null)
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }
  const pick = selected => {
    setFile(selected)
    setPreview(null)
    run(selected, true)
  }
  return <Modal title={`Nhập CLO và ánh xạ PI · ${program.code}`} onClose={onClose} wide>
    <p>Điền hai tab <b>CLO</b> và <b>CLO_PI</b> trong tệp đã tải. Ghi tên tài liệu đã duyệt và vị trí minh chứng cho từng dòng.</p>
    <FileButton accept=".xlsx" label={file?.name || 'Chọn tệp Excel'} onPick={pick} disabled={busy} />
    {busy && <p className="muted">Đang xử lý tệp…</p>}
    {error && <p role="alert" className="alert red">{error}</p>}
    {preview && <>
      <p role="status">{preview.applied ? 'Đã nhập' : 'Có thể nhập'} {preview.clos} CLO và {preview.links} ánh xạ · {preview.errors} dòng lỗi</p>
      {preview.errors > 0 && <p className="alert red">Sửa các dòng lỗi trong Excel rồi chọn lại tệp.</p>}
      {preview.rows.length > 0 && <div className="scroll tall"><table className="tbl compact">
        <thead><tr><th>Dòng Excel</th><th>Mã học phần</th><th>CLO / PI</th><th>Kết quả</th></tr></thead>
        <tbody>{preview.rows.map(r => <tr key={`${r.sheet}:${r.row}`} className={r.status === 'error' ? 'warn-row' : ''}>
          <td>{r.sheet} · {r.row}</td><td>{r.course}</td><td>{r.item}</td>
          <td>{r.message || (r.status === 'unchanged' ? 'Đã có' : preview.applied ? 'Đã nhập' : 'Hợp lệ')}</td>
        </tr>)}</tbody>
      </table></div>}
      <div className="row gap mt">
        <button type="button" className="btn" onClick={onClose}>Đóng</button>
        {!preview.applied && <button type="button" className="btn primary" disabled={busy || preview.errors > 0 || !(preview.clos + preview.links)}
          onClick={() => run(file, false)}>Xác nhận nhập</button>}
      </div>
    </>}
  </Modal>
}
