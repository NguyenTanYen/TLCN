import { useEffect, useRef, useState } from 'react'
import { api } from '../api'
import { ActionButton, Badge, Card, Loading, Modal, useToast } from './ui'
import { useApi } from '../hooks'
import { openMoodle } from '../moodle'

const STATUS = {
  pending: ['Chờ nạp', 'gray'], indexing: ['Đang nạp…', 'blue'], ready: ['Đã nạp', 'green'], failed: ['Lỗi', 'red'], rejected: ['Không đúng môn', 'red'],
  excluded: ['Đã bỏ chọn', 'gray'], missing: ['Không còn trên Moodle', 'amber'],
}
const TYPE_VI = { slide: 'Slide bài giảng', textbook: 'Giáo trình', reference: 'Tài liệu tham khảo' }
const BUSY = ['pending', 'indexing']
const POLL_MS = 4000

const fmtSize = b => (b == null ? '' : b >= 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`)
const fmtTime = t => (t ? new Date(t).toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' }) : '')

const OFFICE = /\.(pptx?|pptm|ppsx|odp|docx?|docm|odt|rtf)$/i
const ACCEPT = 'application/pdf,.pdf,.pptx,.ppt,.pptm,.ppsx,.odp,.docx,.doc,.docm,.odt,.rtf'

function openFile(url, page) {
  const at = (url || '').indexOf('/pluginfile.php/')
  if (at < 0) return
  openMoodle(url.slice(at).split('#')[0] + (page ? `#page=${page}` : ''))
}

export default function SectionMaterials({ cs, canEdit }) {
  const id = cs.id
  const toast = useToast()
  const list = useApi(`/api/class-sections/${id}/materials`)
  const [syncing, setSyncing] = useState(false)
  const synced = useRef(null)
  const [dlg, setDlg] = useState(null)

  useEffect(() => {
    if (!canEdit || !cs.moodle_course_id || synced.current === id) return
    synced.current = id
    setSyncing(true)
    api.post(`/api/class-sections/${id}/materials/sync`).then(() => list.reload())
      .catch(e => toast(`Không đồng bộ được học liệu từ Moodle: ${e.message}`, 'red')).finally(() => setSyncing(false))
  }, [id, canEdit, cs.moodle_course_id])

  const mats = list.data?.materials || []
  const busy = mats.some(m => BUSY.includes(m.status))
  useEffect(() => {
    if (!busy) return
    const t = setInterval(() => list.reload(), POLL_MS)
    return () => clearInterval(t)
  }, [busy])

  if (!cs.moodle_course_id) return <Card><div className="empty"><p>Lớp chưa gắn với khóa học Moodle.</p>
    <p className="muted small">Học liệu được lấy từ các tệp PDF trong khóa học Moodle của lớp – hãy tạo hoặc gắn khóa học Moodle ở đầu trang.</p></div></Card>

  const files = list.data?.moodle_files || []
  const fileOf = m => files.find(f => f.content_hash === m.content_hash)
  const others = files.filter(f => !f.material_id)
  const shown = mats.filter(m => m.status !== 'excluded')
  const excluded = mats.filter(m => m.status === 'excluded')

  const patch = async (m, body) => { await api.patch(`/api/class-sections/${id}/materials/${m.id}`, body); list.reload() }
  const rename = async m => {
    const t = window.prompt('Tên hiển thị của học liệu (SV thấy tên này trong gợi ý đọc):', m.title)
    if (t === null || !t.trim() || t.trim() === m.title) return
    try { await patch(m, { title: t.trim() }); toast('Đã đổi tên học liệu') } catch (e) { toast(e.message, 'red') }
  }
  const pick = async (f, type = 'slide') => {
    await api.post(`/api/class-sections/${id}/materials/moodle`, { cmid: f.cmid, content_hash: f.content_hash, material_type: type })
    list.reload()
  }

  return <>
    <Card title="Học liệu của lớp" actions={canEdit && <div className="row gap">
      <button className="btn sm primary" title="Tải PDF học liệu lên, chọn các lớp cùng môn sẽ nhận; hệ thống tự đăng lên Moodle" onClick={() => setDlg({ kind: 'upload' })}>+ Tải học liệu lên</button>
      <button className="btn sm" title="Lấy học liệu đã có của một lớp cùng môn (ví dụ học kỳ trước)" onClick={() => setDlg({ kind: 'copyfrom' })}>Sao chép từ lớp khác</button>
      <ActionButton className="btn sm" disabled={syncing}
      title="Lấy lại danh sách tệp từ khóa học Moodle (tệp mới, tệp đã thay, tệp đã xóa) và nạp các tệp chờ"
      okMsg={r => `Đã đồng bộ: ${r.added.length} tệp mới, ${r.replaced.length} tệp thay đổi, ${r.missing.length} tệp không còn trên Moodle`}
      onRun={async () => { const r = await api.post(`/api/class-sections/${id}/materials/sync`); list.reload(); return r }}>
      {syncing ? 'Đang đồng bộ…' : 'Đồng bộ từ Moodle'}</ActionButton></div>}>
      <Loading {...list} />
      {list.data && !shown.length ? <div className="empty"><p>Chưa có học liệu.</p>
        <p className="muted small">{canEdit ? 'Bấm "Tải học liệu lên" để đưa PDF vào lớp (và các lớp cùng môn), hoặc "Sao chép từ lớp khác"; cũng có thể tải lên khóa Moodle rồi bấm "Đồng bộ từ Moodle".' : 'Giảng viên phụ trách sẽ tải slide / giáo trình PDF lên.'}</p></div>
      : shown.length > 0 && <table className="tbl">
        <thead><tr><th>Học liệu</th><th>Loại</th><th>Trạng thái</th><th className="num-c">Số trang</th>{canEdit && <th />}</tr></thead>
        <tbody>{shown.map(m => { const [label, tone] = STATUS[m.status] || [m.status, 'gray']
          return <tr key={m.id}>
            <td><b>{m.title}</b>{canEdit && <button className="btn sm ghost" title="Đổi tên hiển thị" aria-label={`Đổi tên ${m.title}`} onClick={() => rename(m)}>✎</button>}
              <div className="muted small">{m.moodle_file_url ? <a href="#" onClick={e => { e.preventDefault(); openFile(m.moodle_file_url) }}>{m.file_name} ↗</a> : m.file_name}{m.origin_name && <> · đổi sang PDF từ <i>{m.origin_name}</i></>}
                {m.file_size ? ` · ${fmtSize(m.file_size)}` : ''}{fileOf(m)?.section ? ` · ${fileOf(m).section}` : ''}</div></td>
            <td>{canEdit ? <select aria-label={`Loại học liệu ${m.title}`} value={m.material_type}
              onChange={e => patch(m, { material_type: e.target.value }).catch(er => toast(er.message, 'red'))}>
              {Object.entries(TYPE_VI).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select> : TYPE_VI[m.material_type]}</td>
            <td><Badge tone={tone}>{label}</Badge>
              {m.status === 'ready' && m.indexed_at && <div className="muted small">{fmtTime(m.indexed_at)}</div>}
              {m.status === 'ready' && m.relevance?.level === 'low' && <div className="small neg">Ít liên quan đến môn ({Math.round(m.relevance.share * 100)}% số trang) – kiểm tra lại tệp có đúng môn không.</div>}
              {m.status === 'ready' && m.relevance?.level === 'off' && <div className="small neg">
                {m.relevance.syllabus_hit === false ? 'Chưa thấy thuật ngữ đặc trưng của môn trong nội dung.' :
                  `Chỉ ${Math.round(m.relevance.share * 100)}% số trang có từ khóa liên quan.`} Hệ thống chưa dùng tệp này để gợi ý ôn tập.
              </div>}
              {m.status === 'ready' && m.duplicate && <div className="small neg">Trùng {Math.round(m.duplicate.share * 100)}% nội dung với “{m.duplicate.title}” – hệ thống không dùng bản này để gợi ý trang (tránh hiện hai lần cùng một trang). Nên bỏ chọn một trong hai.</div>}
              {m.error && <div className="small neg" title={m.error}>{m.error.length > 140 ? `${m.error.slice(0, 140)}…` : m.error}</div>}</td>
            <td className="num-c">{m.n_pages ?? '—'}</td>
            {canEdit && <td className="row gap">
              {(m.status === 'rejected' || (m.status === 'ready' && m.relevance?.level === 'off')) && <ActionButton className="btn sm" okMsg="Đã dùng học liệu này"
                confirm="Tài liệu này bị đánh giá là không đúng môn. Vẫn dùng để gợi ý trang ôn tập?"
                onRun={async () => { await api.post(`/api/class-sections/${id}/materials/${m.id}/accept`); list.reload() }}>Vẫn dùng</ActionButton>}
              {['ready', 'failed'].includes(m.status) && m.source === 'moodle' && <ActionButton className="btn sm" title="Nạp lại (sau khi sửa tệp trên Moodle hoặc khi nạp bị lỗi)"
                okMsg="Đã xếp vào hàng đợi nạp" onRun={async () => { await api.post(`/api/class-sections/${id}/materials/${m.id}/reindex`); list.reload() }}>Nạp lại</ActionButton>}
              {m.status !== 'missing' && m.source === 'moodle' && <button className="btn sm" title="Dùng học liệu này cho các lớp khác cùng môn" onClick={() => setDlg({ kind: 'share', m })}>Dùng cho lớp khác</button>}
              {m.status !== 'missing' && <ActionButton className="btn sm ghost" okMsg="Đã bỏ chọn học liệu"
                confirm={`Bỏ chọn "${m.title}"? Hệ thống sẽ không gợi ý trang của tệp này nữa (chọn lại được).`}
                onRun={async () => { await api.del(`/api/class-sections/${id}/materials/${m.id}`); list.reload() }}>Bỏ chọn</ActionButton>}</td>}
          </tr> })}</tbody>
      </table>}
    </Card>

    {shown.some(m => m.status === 'ready') && <MaterialSearch id={id} />}

    {(others.length > 0 || excluded.length > 0) && <Card title="Tệp khác trong khóa học Moodle">
      <table className="tbl">
        <thead><tr><th>Tệp</th><th>Hoạt động</th><th>Ghi chú</th>{canEdit && <th />}</tr></thead>
        <tbody>
          {excluded.map(m => { const f = fileOf(m)
            return <tr key={`m${m.id}`} className="dim"><td>{m.title}<div className="muted small">{m.file_name}</div></td><td>{f?.activity || '—'}</td>
              <td><Badge>Đã bỏ chọn</Badge></td>
              {canEdit && <td>{f && <ActionButton className="btn sm" okMsg="Đã chọn lại, đang nạp" onRun={() => pick(f, m.material_type)}>Chọn lại</ActionButton>}</td>}</tr> })}
          {others.map(f => <tr key={`f${f.cmid}-${f.content_hash}`}><td>{f.file_name}<div className="muted small">{fmtSize(f.file_size)}{f.section ? ` · ${f.section}` : ''}</div></td>
            <td>{f.activity}</td>
            <td className="muted small">{f.supported ? 'Chưa là học liệu' : OFFICE.test(f.file_name) ? 'Chưa nạp được từ Moodle – bấm "+ Tải học liệu lên" để hệ thống đổi sang PDF' : 'Chỉ nạp được PDF, PowerPoint hoặc Word'}</td>
            {canEdit && <td>{f.supported && <ActionButton className="btn sm" okMsg="Đã chọn, đang nạp" onRun={() => pick(f)}>Chọn làm học liệu</ActionButton>}</td>}</tr>)}
        </tbody>
      </table>
    </Card>}

    {dlg?.kind === 'upload' && <UploadDialog cs={cs} onClose={() => setDlg(null)} onDone={() => list.reload()} />}
    {dlg?.kind === 'share' && <ShareDialog cs={cs} m={dlg.m} onClose={() => setDlg(null)} />}
    {dlg?.kind === 'copyfrom' && <CopyFromDialog cs={cs} onClose={() => setDlg(null)} onDone={() => list.reload()} />}
  </>
}

function MaterialSearch({ id }) {
  const [q, setQ] = useState('')
  const [res, setRes] = useState(null)
  const [busy, setBusy] = useState(false)
  const toast = useToast()
  const run = async e => {
    e.preventDefault()
    if (!q.trim()) return
    setBusy(true)
    try {
      const hits = await api.get(`/api/class-sections/${id}/materials/search?k=8&q=${encodeURIComponent(q.trim())}`)
      const info = hits.length ? null : await api.get(`/api/class-sections/${id}/materials/semantic-info?q=${encodeURIComponent(q.trim())}`).catch(() => null)
      setRes({ q: q.trim(), hits, info })
    }
    catch (er) { toast(er.message, 'red') } finally { setBusy(false) }
  }
  return <Card title="Thử tìm trong học liệu">
    <form className="row gap" onSubmit={run}>
      <input style={{ flex: 1 }} value={q} onChange={e => setQ(e.target.value)} maxLength={2000} aria-label="Nội dung cần tìm"
        placeholder="Gõ câu hỏi hoặc từ khóa, ví dụ: khóa hai pha, chỉ mục B+, phục hồi sau sự cố" />
      <button className="btn primary" disabled={busy || !q.trim()}>{busy ? 'Đang tìm…' : 'Tìm'}</button>
    </form>
    {res && (!res.hits.length ? <p className="muted">Không tìm thấy đoạn nào khớp "{res.q}". Nếu giáo trình bằng tiếng Anh, hãy thử thêm từ khóa tiếng Anh
        (ví dụ "database", "transaction") hoặc nhờ Bộ môn bổ sung cách gọi tương đương vào từ điển thuật ngữ của môn.
        {res.info && <span className="small"><br />Tìm theo nghĩa: {!res.info.enabled ? 'chưa bật (máy chủ chưa có model)' : !res.info.vectors ? 'chưa có vector nào – giáo trình đang được xử lý, thử lại sau vài phút'
          : `${res.info.vectors} đoạn đã có vector; độ gần nghĩa cao nhất ${res.info.top_cos ?? '—'} (cần ≥ ${res.info.search_threshold})`}.</span>}</p>
      : <ol className="mb0">{res.hits.map(h => <li key={h.passage_id} className="mt0" style={{ marginBottom: 10 }}>
        <div><b>{h.moodle_file_url ? <a href="#" onClick={e => { e.preventDefault(); openFile(h.moodle_file_url, h.page_no) }}>{h.material_title} – trang {h.page_no} ↗</a>
          : `${h.material_title} – trang ${h.page_no}`}</b>{h.breadcrumb && <span className="muted"> · {h.breadcrumb}</span>}
          {h.kind !== 'text' && <> <Badge>{h.kind === 'table' ? 'Bảng' : 'Hình'}</Badge></>}</div>
        <div className="small prewrap">{h.snippet}</div>
      </li>)}</ol>)}
  </Card>
}

function useSiblings(cs) {
  const secs = useApi('/api/class-sections').data
  return (secs || []).filter(s => s.course_id === cs.course_id && s.id !== cs.id)
}

function ClassPick({ options, sel, setSel }) {
  if (!options.length) return <p className="muted small">Bạn không phụ trách lớp nào khác của môn này – học liệu chỉ đăng cho lớp hiện tại.</p>
  const ok = options.filter(s => s.moodle_course_id)
  return <div className="pick-list">
    {ok.length > 1 && <label className="pick all"><input type="checkbox" checked={sel.length === ok.length}
      onChange={x => setSel(x.target.checked ? ok.map(s => s.id) : [])} /> <b>Chọn tất cả lớp ({ok.length})</b></label>}
    {options.map(s => <label key={s.id} className={`pick ${s.moodle_course_id ? '' : 'dim'}`}>
      <input type="checkbox" disabled={!s.moodle_course_id} checked={sel.includes(s.id)}
        onChange={x => setSel(x.target.checked ? [...sel, s.id] : sel.filter(i => i !== s.id))} />
      <span className="grow"><b>{s.section_code}</b> <span className="muted small">{s.semester} · {s.n_students} SV</span></span>
      {s.moodle_course_id ? <Badge tone="blue">Moodle #{s.moodle_course_id}</Badge> : <Badge tone="amber">Chưa gắn Moodle</Badge>}
    </label>)}</div>
}

function Results({ res, onClose }) {
  return <>
    <table className="tbl compact"><thead><tr><th>{res[0]?.section_code ? 'Lớp' : 'Học liệu'}</th><th>Kết quả</th></tr></thead>
      <tbody>{res.map((r, i) => <tr key={i}><td><b>{r.section_code || r.title}</b></td>
        <td className="small">{r.ok ? <Badge tone="green">Xong</Badge> : <Badge tone="red">Chưa được</Badge>} {r.message}</td></tr>)}</tbody></table>
    <p className="muted small">Hệ thống đang nạp ở nền – mở tab Học liệu của từng lớp để xem trạng thái (một giáo trình dày có thể mất vài phút).</p>
    <div className="row mt"><span className="grow" /><button className="btn primary" onClick={onClose}>Đóng</button></div>
  </>
}

function UploadDialog({ cs, onClose, onDone }) {
  const options = useSiblings(cs)
  const [file, setFile] = useState(null)
  const [title, setTitle] = useState('')
  const [type, setType] = useState('slide')
  const [week, setWeek] = useState(0)
  const [sel, setSel] = useState([])
  const [res, setRes] = useState(null)
  const [ask, setAsk] = useState(null)
  const run = async (confirm = false) => {
    const r = await api.upload(`/api/class-sections/${cs.id}/materials/upload`, file,
      { title, material_type: type, week, class_section_ids: [cs.id, ...sel].join(','), confirm: confirm ? 'true' : '' })
    if (r.needs_confirm) { setAsk(r.warnings); return }
    setAsk(null); setRes(r.results); onDone?.()
  }
  return <Modal title="Tải học liệu lên" size="md" onClose={onClose}>
    {res ? <Results res={res} onClose={onClose} /> : ask ? <>
      <p className="small"><b>Hệ thống thấy tệp này có vấn đề:</b></p>
      <ul className="small">{ask.map((w, i) => <li key={i}>{w}</li>)}</ul>
      <p className="small">Tệp chưa được đăng lên Moodle. Bạn quyết định có đăng hay không.</p>
      <div className="row mt"><span className="grow" /><button className="btn ghost" onClick={() => setAsk(null)}>Không đăng, quay lại</button>
        <ActionButton className="btn primary" onRun={() => run(true)}>Vẫn đăng</ActionButton></div>
    </> : <>
      <p className="small">Chọn tệp PDF, PowerPoint hoặc Word (slide, giáo trình, đề cương…). Hệ thống đăng tệp lên khóa học Moodle của từng lớp được chọn để sinh viên xem,
        rồi nạp để gợi ý trang cần đọc lại khi SV làm sai. PowerPoint / Word được đổi sang PDF để đọc (mỗi slide là một trang); lớp nhận cả tệp gốc lẫn bản PDF.</p>
      <label className="field"><span>Tệp học liệu</span>
        <input type="file" accept={ACCEPT} onChange={e => { const f = e.target.files?.[0] || null; setFile(f); if (f && !title) setTitle(f.name.replace(/\.[^.]+$/, '')) }} /></label>
      {file && <p className="muted small mt0">{file.name} · {fmtSize(file.size)}{OFFICE.test(file.name) && ' · sẽ được đổi sang PDF (có thể mất vài chục giây)'}</p>}
      <label className="field"><span>Tên hiển thị</span><input value={title} maxLength={255} onChange={e => setTitle(e.target.value)} placeholder="Ví dụ: Giáo trình Database System Concepts" /></label>
      <div className="row gap">
        <label className="field grow"><span>Loại</span><select value={type} onChange={e => setType(e.target.value)}>
          {Object.entries(TYPE_VI).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
        <label className="field"><span>Chủ đề / tuần trên Moodle</span><input type="number" min={0} max={60} value={week} onChange={e => setWeek(e.target.value)} style={{ width: 90 }} /></label>
      </div>
      <p className="small mt"><b>Lớp nhận học liệu</b> – lớp {cs.section_code} luôn được đăng; chọn thêm các lớp cùng môn:</p>
      <ClassPick options={options} sel={sel} setSel={setSel} />
      <div className="row mt"><span className="grow" /><button className="btn ghost" onClick={onClose}>Hủy</button>
        <ActionButton className="btn primary" disabled={!file} onRun={() => run(false)}>{`Đăng cho ${1 + sel.length} lớp`}</ActionButton></div>
    </>}
  </Modal>
}

function ShareDialog({ cs, m, onClose }) {
  const options = useSiblings(cs)
  const [sel, setSel] = useState([])
  const [res, setRes] = useState(null)
  const run = async () => { const r = await api.post(`/api/class-sections/${cs.id}/materials/${m.id}/copy`, { class_section_ids: sel }); setRes(r.results) }
  return <Modal title={`Dùng "${m.title}" cho lớp khác`} size="md" onClose={onClose}>
    {!res ? <>
      <p className="small">Hệ thống đăng cùng tệp lên khóa Moodle của các lớp được chọn (lớp đã có tệp này sẽ được báo lại, không tạo trùng).</p>
      <ClassPick options={options} sel={sel} setSel={setSel} />
      <div className="row mt"><span className="grow" /><button className="btn ghost" onClick={onClose}>Hủy</button>
        <ActionButton className="btn primary" disabled={!sel.length} onRun={run}>{`Đăng cho ${sel.length || ''} lớp`}</ActionButton></div>
    </> : <Results res={res} onClose={onClose} />}
  </Modal>
}

function CopyFromDialog({ cs, onClose, onDone }) {
  const options = useSiblings(cs)
  const [src, setSrc] = useState('')
  const [res, setRes] = useState(null)
  const run = async () => { const r = await api.post(`/api/class-sections/${cs.id}/materials/copy-from/${src}`); setRes(r.results); onDone?.() }
  return <Modal title={`Sao chép học liệu vào lớp ${cs.section_code}`} size="md" onClose={onClose}>
    {!res ? <>
      <p className="small">Lấy <b>toàn bộ học liệu đang dùng</b> của một lớp cùng môn (ví dụ lớp học kỳ trước) sang lớp này: hệ thống đăng từng tệp lên khóa Moodle của lớp {cs.section_code} và nạp lại.</p>
      {options.length ? <select value={src} onChange={e => setSrc(e.target.value)} aria-label="Lớp nguồn">
        <option value="">— Chọn lớp nguồn —</option>
        {options.map(s => <option key={s.id} value={s.id}>{s.section_code} · {s.semester}</option>)}</select>
        : <p className="muted">Bạn không phụ trách lớp nào khác của môn này.</p>}
      <div className="row mt"><span className="grow" /><button className="btn ghost" onClick={onClose}>Hủy</button>
        <ActionButton className="btn primary" disabled={!src} onRun={run}>Sao chép học liệu</ActionButton></div>
    </> : <Results res={res} onClose={onClose} />}
  </Modal>
}
