import { useState } from 'react'
import { api } from '../api'
import { ActionButton, Card, FileButton, Modal } from './ui'

const TONE = { 'tạo': 'green', 'cập nhật': 'amber', 'giữ nguyên': '' }
const SHOWN = 300

function Counts({ counts }) {
  return <table className="tbl compact"><thead><tr><th>Sheet</th><th>Tạo mới</th><th>Cập nhật</th><th>Giữ nguyên</th><th>Lỗi</th></tr></thead>
    <tbody>{Object.entries(counts).map(([n, c]) => <tr key={n}><td><b>{n}</b></td><td>{c['tạo']}</td><td>{c['cập nhật']}</td><td>{c['giữ nguyên']}</td>
      <td>{c['lỗi'] ? <span className="pill" style={{ background: 'var(--red-soft)', color: '#991b1b' }}>{c['lỗi']}</span> : 0}</td></tr>)}</tbody></table>
}

function Provision({ ids, busy, setBusy, onApplied }) {
  const [results, setResults] = useState({})
  const remaining = ids.filter(id => !results[id]?.ok)
  const errors = Object.values(results).filter(r => !r.ok)
  const run = async () => {
    setBusy('moodle')
    try {
      for (const id of remaining) {
        try {
          await api.post(`/api/class-sections/${id}/moodle-provision`)
          setResults(current => ({ ...current, [id]: { id, ok: true } }))
        } catch (e) { setResults(current => ({ ...current, [id]: { id, ok: false, msg: e.message } })) }
      }
      onApplied?.()
    } finally {
      setBusy('')
    }
  }
  return <div className="mt">
    {busy === 'moodle' && <div className="alert" role="status">Đang đồng bộ khóa học và ghi danh lên Moodle…</div>}
    {!!Object.keys(results).length && <p className="small" role="status">Đã đồng bộ {ids.length - remaining.length}/{ids.length} lớp.</p>}
    {!busy && remaining.length > 0 && <ActionButton className="btn" onRun={run}>
      {errors.length ? `Thử lại ${remaining.length} lớp chưa đồng bộ` : `Đồng bộ ${ids.length} lớp lên Moodle`}</ActionButton>}
    {!busy && errors.length > 0 && <div className="alert red mt"><ul className="small">{errors.map(x => <li key={x.id}>Lớp #{x.id} · {x.msg}</li>)}</ul></div>}
  </div>
}

function Accounts({ list }) {
  const csv = () => {
    const body = ['Mã GV,Họ tên,Tên đăng nhập,Mật khẩu tạm', ...list.map(a => [a.lecturer_code, a.full_name, a.username, a.password].map(x => `"${String(x).replace(/"/g, '""')}"`).join(','))].join('\r\n')
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + body], { type: 'text/csv;charset=utf-8' })); a.download = 'tai_khoan_giang_vien_moi.csv'; a.click()
    setTimeout(() => URL.revokeObjectURL(a.href), 2000)
  }
  return <div className="mt">
    <div className="alert amber">Đã tạo <b>{list.length}</b> tài khoản giảng viên mới. Mật khẩu tạm chỉ hiện ở đây một lần – hãy tải về và gửi cho giảng viên (có thể đặt lại sau ở mục "Giảng viên và tài khoản").</div>
    <button className="btn mt" type="button" onClick={csv}>Tải danh sách tài khoản (.csv)</button>
    <div style={{ maxHeight: 260, overflow: 'auto' }}><table className="tbl compact mt"><thead><tr><th>Mã GV</th><th>Họ tên</th><th>Tên đăng nhập</th><th>Mật khẩu tạm</th></tr></thead>
      <tbody>{list.map(a => <tr key={a.user_id}><td>{a.lecturer_code}</td><td>{a.full_name}</td><td>{a.username}</td><td><code>{a.password}</code></td></tr>)}</tbody></table></div>
  </div>
}

const KINDS = [
  { id: 'lecturers', title: '1. Giảng viên', help: 'Danh sách giảng viên: mã GV, họ tên, bộ môn đã có trong danh mục, email. Mỗi giảng viên được cấp tài khoản đăng nhập (tên đăng nhập = mã GV viết thường); mật khẩu tạm hiện một lần sau khi nhập.' },
  { id: 'courses', title: '2. Môn học', help: 'Danh sách môn học (mã môn, tên, tín chỉ, tiên quyết, chỉ tiêu CĐR, CTĐT). Nhập trước để phân công có môn để chọn.' },
  { id: 'teaching', title: '3. Phân công giảng dạy', help: 'Giảng viên nào dạy môn nào, học kỳ nào, bao nhiêu lớp. Mỗi dòng là một lớp (điền Mã lớp HP) hoặc nhiều lớp (để trống Mã lớp HP, điền Số lớp). Môn hoặc giảng viên chưa có thì điền thêm tên (và số tín chỉ cho môn) để tạo mới; giảng viên mới được cấp tài khoản. Sau khi nhập, bấm đồng bộ để tạo khóa học và ghi danh giảng viên trên Moodle.' },
  { id: 'assessment', title: '4. Phân công đánh giá PI', help: 'Ai chịu trách nhiệm đo PI ở môn nào trong học kỳ (khác với phân công giảng dạy). Môn khóa luận có thể chọn "Tất cả GV hướng dẫn".' },
  { id: 'students', title: '5. Sinh viên theo lớp', help: 'Danh sách sinh viên và lớp học phần họ học. Cần có sẵn lớp học phần (bước 3). Chỉ ghi năm học + học kỳ khi một mã lớp có ở nhiều học kỳ; nhập sinh viên không tạo học kỳ mới.' },
  { id: 'program', title: '6. Chương trình đào tạo', help: 'Khi có quyết định ban hành hoặc điều chỉnh CTĐT: chép nội dung quyết định và phụ lục vào file Excel gồm các sheet CTĐT, PLO, PI, Học phần CTĐT, Đóng góp PI, CLO, CLO-PI (file mẫu đã điền sẵn dữ liệu hiện có). Hệ thống không tự đọc file PDF/Word. Xem trước từng dòng tạo hoặc cập nhật, báo lỗi theo số dòng rồi mới lưu; không xóa gì chỉ vì thiếu dòng trong file.' },
  { id: 'lecturer_profiles', title: 'Hồ sơ giảng viên chờ cấp', help: 'Nhập mã, họ tên, bộ môn và email định danh. Trưởng bộ môn cấp tài khoản ở bước tiếp theo.' },
  { id: 'departments', title: 'Bộ môn và phân quyền', help: 'Nhập danh mục bộ môn, tài khoản Trưởng bộ môn, bộ môn quản lý học phần và hồ sơ giảng viên. Học phần phải có sẵn. Hồ sơ giảng viên chỉ được chuẩn bị để Trưởng bộ môn cấp tài khoản sau.' },
]

export default function ExcelImport({ scope, label = 'Nhập Excel', className = 'btn', onApplied }) {
  const [open, setOpen] = useState(false)
  const [busy, setBusy] = useState('')
  const [hasSecrets, setHasSecrets] = useState(false)
  const title = KINDS.find(k => k.id === scope).title.replace(/^\d\. /, '')
  const close = () => {
    if (hasSecrets && !window.confirm('Mật khẩu tạm sẽ ẩn sau khi đóng. Bạn đã lưu thông tin cần thiết?')) return
    setHasSecrets(false)
    setOpen(false)
  }
  return <>
    <button type="button" className={className} onClick={() => setOpen(true)}>{label}</button>
    {open && <Modal title={`Nhập Excel · ${title}`} wide onClose={close} busy={!!busy}>
      <WorkbookImport kind={scope} onApplied={onApplied} busy={busy} setBusy={setBusy} setHasSecrets={setHasSecrets} />
    </Modal>}
  </>
}

function WorkbookImport({ kind, onApplied, busy, setBusy, setHasSecrets }) {
  const [file, setFile] = useState(null)
  const [pre, setPre] = useState(null)
  const [done, setDone] = useState(null)
  const [onlyChanged, setOnlyChanged] = useState(true)
  const [err, setErr] = useState('')
  const cur = KINDS.find(k => k.id === kind)

  const check = async f => {
    setFile(f); setPre(null); setDone(null); setErr(''); setBusy('preview')
    try { setPre(await api.upload(`/api/import/catalog?scope=${kind}&dry_run=true`, f)) }
    catch (e) { setErr(e.message) } finally { setBusy('') }
  }
  const rows = pre ? (onlyChanged ? pre.rows.filter(r => r.action !== 'giữ nguyên') : pre.rows) : []
  const provision = done ? [...new Set([...done.new_section_ids, ...done.lecturer_changed_ids, ...(done.unsynced_section_ids || [])])] : []
  const resumeSync = kind === 'teaching' && !!pre?.n_unsynced_sections && !!pre?.moodle_configured

  return <>
    {!done && <Card>
      <p className="small">{cur.help}</p>
      <div className="row gap wrap">
        <ActionButton className="btn" onRun={() => api.download(`/api/import/template.xlsx?scope=${kind}`, `Mau_nhap_${kind}.xlsx`)}>Tải file Excel mẫu</ActionButton>
        <FileButton label="Chọn file đã điền (.xlsx)" accept=".xlsx" onPick={check} disabled={!!busy} />
        {file && <span className="muted small">{file.name}</span>}
      </div>
    </Card>}

    {(busy === 'preview' || busy === 'apply') && <div className="alert" role="status">{busy === 'preview' ? 'Đang kiểm tra file…' : 'Đang ghi dữ liệu vào hệ thống…'}</div>}
    {err && <div className="alert red">{err}</div>}

    {pre && !done && <Card title="Xem trước kết quả nhập">
      <div className="scroll"><Counts counts={pre.counts} /></div>
      {pre.n_errors > 0 ? <>
        <div className="alert red mt">File có {pre.n_errors} lỗi nên chưa thể nhập. Sửa trong Excel rồi chọn lại file.</div>
        <div style={{ maxHeight: 320, overflow: 'auto' }}><table className="tbl compact"><thead><tr><th>Sheet</th><th>Dòng</th><th>Lỗi</th></tr></thead>
          <tbody>{pre.errors.map((e, i) => <tr key={i}><td>{e.sheet}</td><td>{e.row ?? '—'}</td><td>{e.message}</td></tr>)}</tbody></table></div>
      </> : <>
        {pre.new_courses?.length > 0 && <div className="alert amber mt">Sẽ tạo môn học mới: {pre.new_courses.join('; ')}.</div>}
        {pre.warnings?.length > 0 && <div className="alert amber mt"><b>Cảnh báo (ô trống được điền mặc định, sửa lại sau trên hệ thống):</b><ul className="small">{pre.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul></div>}
        {pre.new_accounts > 0 && <div className="alert amber mt">Sẽ tạo {pre.new_accounts} tài khoản giảng viên mới (mật khẩu tạm hiện sau khi nhập).</div>}
        {pre.new_head_accounts > 0 && <div className="alert amber mt">Sẽ tạo {pre.new_head_accounts} tài khoản Trưởng bộ môn. Mật khẩu tạm hiện một lần sau khi nhập.</div>}
        {pre.new_semesters.length > 0 && <div className="alert amber mt">Sẽ tạo thêm học kỳ: {pre.new_semesters.join(', ')} (ngày bắt đầu/kết thúc mặc định, chỉnh lại sau nếu cần).</div>}
        <label className="row gap check mt"><input type="checkbox" checked={onlyChanged} onChange={e => setOnlyChanged(e.target.checked)} /> Chỉ hiện dòng có thay đổi</label>
        <div style={{ maxHeight: 360, overflow: 'auto' }}><table className="tbl compact"><thead><tr><th>Sheet</th><th>Dòng</th><th>Việc làm</th><th>Nội dung</th><th>Chi tiết</th></tr></thead>
          <tbody>{rows.slice(0, SHOWN).map((r, i) => <tr key={i}><td>{r.sheet}</td><td>{r.row}</td>
            <td><span className={`pill ${TONE[r.action] === 'green' ? 'blue' : ''}`}>{r.action}</span></td><td>{r.label}</td><td className="small muted">{r.detail}</td></tr>)}
            {!rows.length && <tr><td colSpan="5" className="muted">Không có dòng nào thay đổi.</td></tr>}</tbody></table></div>
        {(rows.length > SHOWN || pre.truncated) && <p className="muted small">Chỉ hiển thị {SHOWN} dòng đầu; toàn bộ dòng vẫn được xử lý.</p>}
        <div className="mt"><ActionButton className="btn primary" disabled={(!pre.changes && !resumeSync) || !!busy}
          confirm={pre.changes ? `Ghi ${pre.changes} thay đổi vào hệ thống?` : undefined}
          onRun={async () => {
            setBusy('apply'); setErr('')
            try {
              const result = await api.upload(`/api/import/catalog?scope=${kind}&dry_run=false`, file)
              if (!result.applied) { setPre(result); return }
              setHasSecrets(!!(result.accounts?.length || result.head_accounts?.length))
              setDone(result); onApplied?.()
            } catch (e) { setErr(e.message) } finally { setBusy('') }
          }}>{pre.changes ? `Nhập vào hệ thống (${pre.changes} thay đổi)` : resumeSync ? 'Tiếp tục bước đồng bộ Moodle' : 'Nhập vào hệ thống'}</ActionButton>
          {!pre.changes && !resumeSync && <span className="muted small"> Không có gì mới để nhập.</span>}</div>
      </>}
    </Card>}

    {done && <Card title="Đã nhập xong">
      <div className="alert green" role="status">{done.changes ? `Đã ghi ${done.changes} thay đổi.` : 'Dữ liệu lớp trên hệ thống đã khớp với tệp.'}</div>
      {kind === 'students' && <p className="muted small">Sinh viên mới được ghi danh vào hệ thống; để ghi danh lên Moodle, vào từng lớp và bấm nút đồng bộ Moodle.</p>}
      {done.warnings?.length > 0 && <div className="alert amber mt"><b>Cần bổ sung sau:</b><ul className="small">{done.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul></div>}
      {done.new_courses?.length > 0 && <p className="small">Môn học mới được tạo: {done.new_courses.join('; ')}. Hãy vào mục Học phần bổ sung đề cương và chuẩn đầu ra.</p>}
      {done.accounts?.length > 0 && <Accounts list={done.accounts} />}
      {done.head_accounts?.length > 0 && <>
        <div className="alert amber mt">Mật khẩu Trưởng bộ môn chỉ hiện một lần. Gửi riêng cho người được phân công.</div>
        <table className="tbl compact"><thead><tr><th>Bộ môn</th><th>Tên đăng nhập</th><th>Mật khẩu tạm</th></tr></thead>
          <tbody>{done.head_accounts.map(a => <tr key={a.username}><td>{a.department}</td><td>{a.username}</td><td><code>{a.password}</code></td></tr>)}</tbody>
        </table>
      </>}
      {done.moodle_accounts?.status === 'error' && <div className="alert red mt">Chưa tạo được tài khoản giảng viên trên Moodle: {done.moodle_accounts.message}. Tài khoản sẽ được tạo khi đồng bộ lớp.</div>}
      {(kind === 'teaching' || kind === 'all') && provision.length > 0 && (done.moodle_configured
        ? <Provision ids={provision} busy={busy} setBusy={setBusy} onApplied={onApplied} />
        : <div className="alert amber mt">Chưa cấu hình kết nối Moodle (MOODLE_URL, MOODLE_WS_TOKEN) nên {provision.length} lớp mới chỉ có trên hệ thống; cấu hình xong sẽ đồng bộ ở mục Giảng viên và tài khoản hoặc nhập lại file.</div>)}
    </Card>}
  </>
}
