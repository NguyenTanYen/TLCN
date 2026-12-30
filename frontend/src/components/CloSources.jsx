import { useState } from 'react'
import { api } from '../api'
import { ActionButton, Badge, Field, Modal } from './ui'

export function CloSourceDetails({ course, canEdit, reload }) {
  const source = course.clo_source
  if (!source) return null
  return <details className="mb no-print">
    <summary>Đối chiếu CLO với đề cương nguồn</summary>
    <p className="small muted">{source.file}</p>
    {source.clos.length === 0 ? <p className="muted">Tệp có bảng CLO nhưng chưa có mô tả để nhập.</p> :
      <div className="scroll"><table className="tbl compact">
        <thead><tr><th>CLO và trang PDF</th><th>Mô tả trong đề cương</th><th>Tham chiếu ghi trong tệp</th><th>Đối chiếu</th></tr></thead>
        <tbody>{source.clos.map(c => <tr key={c.code}><td><b>{c.code}</b><div className="small muted">Trang {c.pages.join(', ')}</div></td>
          <td className="wrap-cell">{c.text}</td><td>{c.refs.join(', ') || '—'}</td>
          <td>{c.state === 'matched' ? <Badge tone="green">Khớp</Badge> : c.state === 'different'
            ? <Badge tone="amber">Khác mô tả đã lưu</Badge>
            : canEdit ? <ActionButton className="btn sm" okMsg="Đã thêm CLO từ đề cương"
              onRun={async () => { await api.post(`/api/courses/${course.id}/syllabus/source-clos/${c.code}`); await reload() }}>Thêm CLO</ActionButton>
              : <Badge tone="amber">Chưa nhập</Badge>}</td></tr>)}</tbody>
      </table></div>}
  </details>
}

export function PIMappingCell({ course, program, pi, canEdit, reload }) {
  const [open, setOpen] = useState(false)
  const [choice, setChoice] = useState('')
  const [level, setLevel] = useState('')
  const candidates = pi.suggested_clos || []
  const reviewed = pi.reviewed_evidence
  const available = course.clos.filter(c => !pi.clos?.some(m => m.clo_id === c.id))
  const rank = id => reviewed?.clos.some(c => c.clo_id === id) ? 2 : Number(candidates.some(c => c.clo_id === id))
  const ordered = [...available].sort((a, b) => rank(b.id) - rank(a.id))
  const selected = course.clos.find(c => String(c.id) === choice)
  const suggestion = candidates.find(c => String(c.clo_id) === choice)
  const close = () => { setOpen(false); setChoice(''); setLevel('') }

  return <>
    {pi.clos?.length ? pi.clos.map(m => <div key={m.clo_id}>
      <span className="pill blue">{course.clos.find(c => c.id === m.clo_id)?.clo_code} ({m.level})</span>
      {m.source_reference && <div className="small muted">{m.source_reference}</div>}
    </div>) : <Badge tone="amber">{course.clos.length ? 'Chưa gắn CLO' :
      course.clo_source ? 'Chưa có CLO đã nhập' : course.clo_reference_outline ?
        'Cần xác nhận đề cương 2026' : 'Thiếu đề cương đúng mã'}</Badge>}
    {reviewed && <details className="small no-print">
      <summary>Đã đối chiếu nội dung {reviewed.clos.map(c => c.code).join(', ')}</summary>
      <p>{reviewed.reason}</p>
      <p className="muted">{reviewed.file} · {reviewed.clos.map(c => `${c.code} trang ${c.pages.join(', ')}`).join(' · ')}</p>
      <p className="muted">Cần xác nhận mức đóng góp và phê duyệt ánh xạ.</p>
    </details>}
    {!pi.covered && !reviewed && candidates.length > 0 && <div className="small muted no-print">Đối chiếu {candidates.map(c => c.code).join(', ')}</div>}
    {canEdit && available.length > 0 && <button type="button" className="btn sm ghost no-print" onClick={() => setOpen(true)}>
      {pi.covered ? 'Thêm ánh xạ' : 'Gắn CLO'}
    </button>}
    {open && <Modal title={`Gắn CLO cho ${pi.pi_code} · ${program.code}`} onClose={close}>
      <p className="muted">{pi.description}</p>
      <Field label="CLO"><select value={choice} onChange={e => setChoice(e.target.value)}>
        <option value="">Chọn CLO</option>
        {ordered.map(c => <option key={c.id} value={c.id}>{c.clo_code}{rank(c.id) === 2 ? ' · đã đối chiếu nội dung' :
          rank(c.id) === 1 ? ' · gợi ý đối chiếu' : ''}</option>)}
      </select></Field>
      {selected && <p>{selected.description}</p>}
      {suggestion && <p className="small muted">{suggestion.reason} Trang {suggestion.pages.join(', ')} · {suggestion.refs.join(', ') || 'Đối chiếu mô tả'}.</p>}
      <Field label="Mức đóng góp của CLO" hint="Chọn mức I/R/M của CLO. Mức trong Phụ lục II áp dụng cho cả học phần.">
        <select value={level} onChange={e => setLevel(e.target.value)}>
          <option value="">Chọn mức</option><option value="I">I · Giới thiệu</option>
          <option value="R">R · Củng cố</option><option value="M">M · Thành thạo</option>
        </select>
      </Field>
      <ActionButton className="btn primary" disabled={!choice || !level} okMsg="Đã lưu ánh xạ CLO–PI" onRun={async () => {
        await api.post(`/api/courses/${course.id}/syllabus/pi-links`, { pi_id: pi.id, clo_id: Number(choice), level })
        close(); await reload()
      }}>Lưu ánh xạ</ActionButton>
    </Modal>}
  </>
}
