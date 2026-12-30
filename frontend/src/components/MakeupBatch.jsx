import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { ActionButton, Loading, Modal, useToast } from './ui'

export default function MakeupBatch({ exam, onClose, onSaved }) {
  const url = '/api/exams/' + exam.id + '/makeup'
  const { data, ...loading } = useApi(url)
  const nav = useNavigate()
  const toast = useToast()
  const [kind, setKind] = useState('excel')
  const [when, setWhen] = useState('')
  const [selected, setSelected] = useState(null)
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [busy, setBusy] = useState(false)
  const ids = data?.students.map(s => s.id) || []
  const group = selected ?? (ids.length === 1 ? ids : [])
  const batch = data?.batches.find(b => String(b.id) === kind)
  const create = kind === 'online' || kind === 'paper'
  const future = !create && !!when && Date.parse(when + '+07:00') > Date.now()
  const path = id => '/sections/' + exam.class_section_id + '/exams/' + id
  const submit = async () => {
    setBusy(true)
    try {
      if (create) {
        const r = await api.post(url, { kind, student_ids: group, when })
        onClose()
        nav(path(r.id) + '?step=release')
        return
      }
      const result = await api.upload(url + '/results', file, { when, source_id: batch?.id, confirm: preview?.token })
      if (!preview) setPreview(result)
      else {
        toast('Đã ghi điểm làm bù cho ' + result.saved + ' sinh viên.')
        await onSaved()
      }
    } catch (err) {
      setPreview(null)
      toast(err.message, 'red')
    } finally { setBusy(false) }
  }
  return <Modal title="Tổ chức và nhận điểm làm bù" wide busy={busy} onClose={onClose}>
    <Loading {...loading} />
    {data && <div className="stack makeup-form">
      <div className="row gap wrap">
        <label>Hình thức hoặc đợt đã tạo
          <select value={kind} disabled={busy} onChange={ev => { setKind(ev.target.value); setPreview(null); setFile(null); setSelected(null); setWhen('') }}>
            <option value="excel">Nhập điểm từ Excel</option>
            {data.quiz && <><option value="online">Tạo Quiz Moodle cho nhóm vắng</option>
              <option value="paper">Tạo đề giấy và quét phiếu</option></>}
            {data.batches.map(b => <option key={b.id} value={b.id}>Nhận điểm #{b.id} · {b.kind === 'online' ? 'Moodle' : 'Giấy'} · {b.codes.length} SV</option>)}
          </select>
        </label>
        <label>{create ? 'Giờ dự kiến' : 'Giờ thi thực tế'} (Việt Nam)
          <input type="datetime-local" disabled={busy} value={when} onChange={ev => { setWhen(ev.target.value); setPreview(null) }} />
        </label>
      </div>
      {future && <p className="bad-t small" role="alert">Thời gian thi bù không được ở tương lai.</p>}
      {kind === 'excel' && <>
        <div className="row gap wrap">
          <ActionButton onRun={() => api.download(url + '?template=true', 'Lam_bu_' + exam.id + '.xlsx')}>Tải mẫu · {ids.length} SV vắng</ActionButton>
          <input aria-label="Tệp điểm làm bù" type="file" accept=".xlsx" disabled={busy} onChange={ev => { setFile(ev.target.files[0]); setPreview(null) }} />
        </div>
        <p className="small muted">Dán điểm theo câu vào mẫu để tính đúng CLO. Bỏ trống cả dòng điểm nếu chưa thi. Điểm 0 vẫn được ghi nhận.</p>
      </>}
      {create && <>
        <p className="small">Dùng lại câu hỏi và thang điểm của bài gốc. {kind === 'online' ? 'Mở đề nháp để đặt giờ và phát hành cho nhóm trên Moodle.' : 'Mở đề nháp để sinh mã đề, in và quét phiếu.'} Sau khi chấm, về bài gốc và chọn Nhận điểm.</p>
        <div className="makeup-list"><table className="tbl"><thead><tr><th>
          <input type="checkbox" aria-label="Chọn tất cả" checked={!!ids.length && group.length === ids.length} onChange={ev => setSelected(ev.target.checked ? ids : [])} />
        </th><th>MSSV</th><th>Họ tên · đã chọn {group.length}/{ids.length}</th></tr></thead>
        <tbody>{data.students.map(s => <tr key={s.id}><td>
          <input type="checkbox" aria-label={s.student_code} checked={group.includes(s.id)} onChange={ev => setSelected(ev.target.checked ? [...group, s.id] : group.filter(i => i !== s.id))} />
        </td><td>{s.student_code}</td><td>{s.full_name}</td></tr>)}</tbody></table></div>
      </>}
      {batch && <><Link to={path(batch.id)}>{batch.title} ↗</Link>
        <p className="small muted">Chỉ lấy bài đã chấm của sinh viên được giao và còn vắng ở bài gốc. Bài đã có điểm được giữ nguyên.</p></>}
      {exam.publish_flag && !create && <p className="small muted">Sau khi lưu, chọn Gửi lại lên Moodle để cập nhật kết quả đã công bố.</p>}
      {preview && <><strong>{preview.note}</strong>
        <div className="makeup-list"><table className="tbl"><thead><tr><th>MSSV</th><th>Họ tên</th><th>Điểm / {preview.maximum}</th></tr></thead>
          <tbody>{preview.rows.map(r => <tr key={r.code}><td>{r.code}</td><td>{r.name}</td><td>{r.total}</td></tr>)}</tbody>
        </table></div></>}
      <div className="row gap wrap">
        <button className="btn primary" disabled={busy || !when || future || (create ? !group.length : !file && !batch)} onClick={submit}>
          {busy ? 'Đang xử lý…' : create ? 'Tạo đề nháp' : preview ? 'Ghi điểm và phân tích · ' + preview.rows.length + ' SV' : 'Xem trước điểm'}
        </button>
        <button className="btn" disabled={busy} onClick={onClose}>Hủy</button>
      </div>
    </div>}
  </Modal>
}
