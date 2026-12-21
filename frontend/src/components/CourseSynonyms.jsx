import { useState } from 'react'
import { api } from '../api'
import { useApi } from '../hooks'
import { ActionButton, Badge, Card, Field, Loading, Modal } from './ui'

const MAX_BYTES = 48 * 1024
const SOURCE_LABELS = { default: 'Từ điển mặc định', custom: 'Từ điển đã lưu', none: 'Chưa có từ điển' }

export default function CourseSynonyms({ courseId }) {
  const path = `/api/courses/${courseId}/synonyms`
  const { data, error, loading, setData, reload } = useApi(path)
  const [editing, setEditing] = useState(false)
  const groups = (data?.content || '').split(/\r?\n/).map(line => line.trim())
    .filter(line => line && !line.startsWith('#'))

  return <Card title="Từ điển đồng nghĩa" actions={data && <div className="row gap wrap">
    <Badge>{SOURCE_LABELS[data.source]}</Badge>
    {data.can_edit && <button className="btn sm primary" onClick={() => setEditing(true)}>
      {data.source === 'none' ? 'Nhập từ điển' : 'Chỉnh sửa'}
    </button>}
  </div>}>
    <Loading error={error} loading={loading} />
    {error && <button className="btn sm" onClick={reload}>Tải lại</button>}
    {data && <>
      <p className="muted small">Dùng chung cho các lớp của học phần khi tìm kiếm học liệu và gợi ý trang đọc lại.</p>
      {!data.can_edit && <p className="muted small">Bạn có quyền xem. Quản trị viên và giảng viên đứng lớp của học phần có thể chỉnh sửa.</p>}
      {groups.length ? <div className="scroll tall"><table className="tbl">
        <thead><tr><th scope="col">Nhóm</th><th scope="col">Thuật ngữ tương đương</th></tr></thead>
        <tbody>{groups.map((line, i) => <tr key={i}><td>{i + 1}</td><td>{line.split('|').map(term => term.trim()).join(' · ')}</td></tr>)}</tbody>
      </table></div> : <p>Học phần vẫn tìm kiếm học liệu bằng từ khóa đã nhập.</p>}
      {editing && <SynonymEditor path={path} previous={data.content} onClose={() => setEditing(false)}
        onSaved={result => { setData(result); setEditing(false) }} />}
    </>}
  </Card>
}

function SynonymEditor({ path, previous, onClose, onSaved }) {
  const [content, setContent] = useState(previous || '')
  const [fileError, setFileError] = useState('')
  const [reading, setReading] = useState(false)
  const [saving, setSaving] = useState(false)

  async function readFile(event) {
    const file = event.target.files?.[0]
    if (!file) return
    event.target.value = ''
    setFileError('')
    if (!file.name.toLowerCase().endsWith('.txt') || file.size > MAX_BYTES) {
      setFileError('Chọn tệp .txt mã hóa UTF-8, tối đa 48 KB.')
      return
    }
    setReading(true)
    try {
      const text = new TextDecoder('utf-8', { fatal: true }).decode(await file.arrayBuffer())
      setContent(text.replace(/\r\n?/g, '\n'))
    } catch {
      setFileError('Không đọc được tệp. Hãy lưu lại dưới dạng văn bản UTF-8.')
    } finally {
      setReading(false)
    }
  }

  async function save() {
    setSaving(true)
    try {
      onSaved(await api.put(path, { content, previous }))
    } finally {
      setSaving(false)
    }
  }

  return <Modal title={previous === null ? 'Nhập từ điển đồng nghĩa' : 'Chỉnh sửa từ điển đồng nghĩa'}
    onClose={() => { if (!saving) onClose() }}>
    <p className="small">Nội dung đã lưu áp dụng cho tất cả lớp của học phần này.</p>
    <Field label="Tệp từ điển (.txt, UTF-8)">
      <input type="file" accept=".txt,text/plain" disabled={reading || saving} onChange={readFile} />
    </Field>
    {fileError && <p role="alert">{fileError}</p>}
    <Field label="Nội dung từ điển" hint="Mỗi dòng là một nhóm. Ngăn các cụm bằng dấu |. Bắt đầu dòng bằng # để ghi chú. Tệp được nạp vào ô này để kiểm tra trước khi lưu.">
      <textarea rows={12} value={content} disabled={reading || saving} onChange={e => setContent(e.target.value)}
        placeholder="kho dữ liệu | data warehouse | dwh" />
    </Field>
    <div className="row gap mt">
      <span className="grow" />
      <button className="btn ghost" disabled={saving} onClick={onClose}>Hủy</button>
      <ActionButton className="btn primary" disabled={reading || content.trim() === '' || content === previous}
        okMsg="Đã lưu từ điển đồng nghĩa" onRun={save}>Lưu từ điển</ActionButton>
    </div>
  </Modal>
}
