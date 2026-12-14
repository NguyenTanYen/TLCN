import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { PageHelp } from '../components/Help'
import { api } from '../api'
import { ActionButton, Card, FileButton } from '../components/ui'

const TONE = { 'tạo': 'green', 'cập nhật': 'amber', 'giữ nguyên': '' }
const SHOWN = 300

function Counts({ counts }) {
  return <table className="tbl compact"><thead><tr><th>Sheet</th><th>Tạo mới</th><th>Cập nhật</th><th>Giữ nguyên</th><th>Lỗi</th></tr></thead>
    <tbody>{Object.entries(counts).map(([n, c]) => <tr key={n}><td><b>{n}</b></td><td>{c['tạo']}</td><td>{c['cập nhật']}</td><td>{c['giữ nguyên']}</td>
      <td>{c['lỗi'] ? <span className="pill" style={{ background: 'var(--red-soft)', color: '#991b1b' }}>{c['lỗi']}</span> : 0}</td></tr>)}</tbody></table>
}

function Provision({ ids, auto }) {
  const [res, setRes] = useState(null)
  const [running, setRunning] = useState(false)
  const started = useRef(false)
  const run = async () => {
    setRunning(true)
    const out = []
    for (const id of ids) {
      try { const r = await api.post(`/api/class-sections/${id}/moodle-provision`); out.push({ id, ok: true, r }) }
      catch (e) { out.push({ id, ok: false, msg: e.message }) }
      setRes([...out])
    }
    setRunning(false)
    return out
  }
  useEffect(() => { if (auto && !started.current) { started.current = true; run().catch(() => setRunning(false)) } }, [])
  const bad = (res || []).filter(x => !x.ok)
  return <div className="mt">
    {running && <div className="alert">Đang tạo khóa học và ghi danh giảng viên trên Moodle… {res?.length || 0}/{ids.length} lớp</div>}
    {!running && <ActionButton className="btn" onRun={run} okMsg={r => `Đã đồng bộ ${r.filter(x => x.ok).length}/${r.length} lớp lên Moodle`}>
      {res ? 'Đồng bộ lại các lớp lỗi và toàn bộ' : `Tạo khóa học Moodle cho ${ids.length} lớp vừa nhập`}</ActionButton>}
    {res && !running && <>
      {!bad.length && <div className="alert green mt">Đã đồng bộ {res.length}/{ids.length} lớp: khóa học Moodle đã có, giảng viên được ghi danh làm giáo viên.</div>}
      {bad.length > 0 && <div className="alert red mt">{bad.length} lớp chưa đồng bộ được:<ul className="small">{bad.map(x => <li key={x.id}>Lớp #{x.id}: {x.msg}</li>)}</ul></div>}
    </>}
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
  { id: 'all', title: 'File tổng (khuyên dùng)', help: 'Một file Excel nhiều sheet: Giảng viên, Môn học, Lớp học phần, Phân công đánh giá, Sinh viên. Sheet nào chưa cần cứ để trống. Hệ thống xem trước để bạn duyệt, rồi mới ghi; môn, giảng viên, học kỳ, lớp chưa có sẽ tự tạo, tài khoản giảng viên tự cấp, khóa học Moodle tự tạo. Ô trống được điền mặc định và báo ở mục cảnh báo để sửa sau trên hệ thống.', next: [['/sections', 'Xem lớp học phần'], ['/lecturers', 'Xem giảng viên và tài khoản']] },
  { id: 'lecturers', title: '1. Giảng viên', help: 'Danh sách giảng viên: mã GV, họ tên, bộ môn (Công nghệ phần mềm, Hệ thống thông tin, Mạng và An ninh mạng, Trí tuệ nhân tạo), email. Mỗi giảng viên được cấp tài khoản đăng nhập (tên đăng nhập = mã GV viết thường); mật khẩu tạm hiện một lần sau khi nhập.', next: [['/lecturers', 'Xem giảng viên và tài khoản']] },
  { id: 'courses', title: '2. Môn học', help: 'Danh sách môn học (mã môn, tên, tín chỉ, tiên quyết, chỉ tiêu CĐR, CTĐT). Nhập trước để phân công có môn để chọn.', next: [['/courses', 'Xem học phần']] },
  { id: 'teaching', title: '3. Phân công giảng dạy', help: 'Giảng viên nào dạy môn nào, học kỳ nào, bao nhiêu lớp. Mỗi dòng là một lớp (điền Mã lớp HP) hoặc nhiều lớp (để trống Mã lớp HP, điền Số lớp). Môn hoặc giảng viên chưa có thì điền thêm tên (và số tín chỉ cho môn) để tạo mới; giảng viên mới được cấp tài khoản. Sau khi nhập, hệ thống tự tạo khóa học Moodle và ghi danh giảng viên.', next: [['/sections', 'Xem lớp học phần']] },
  { id: 'assessment', title: '4. Phân công đánh giá PI', help: 'Ai chịu trách nhiệm đo PI ở môn nào trong học kỳ (khác với phân công giảng dạy). Môn khóa luận có thể chọn "Tất cả GV hướng dẫn".', next: [['/pi-plans', 'Xem phân công đo PI']] },
  { id: 'students', title: '5. Sinh viên theo lớp', help: 'Danh sách sinh viên và lớp học phần họ học. Cần có sẵn lớp học phần (bước 3). Chỉ ghi năm học + học kỳ khi một mã lớp có ở nhiều học kỳ; nhập sinh viên không tạo học kỳ mới.', next: [['/sections', 'Xem lớp học phần']] },
  { id: 'program', title: '6. Chương trình đào tạo', help: 'Khi có quyết định ban hành hoặc điều chỉnh CTĐT: chép nội dung quyết định và phụ lục vào file Excel gồm các sheet CTĐT, PLO, PI, Học phần CTĐT, Đóng góp PI, CLO, CLO-PI (file mẫu đã điền sẵn dữ liệu hiện có). Hệ thống không tự đọc file PDF/Word. Xem trước từng dòng tạo hoặc cập nhật, báo lỗi theo số dòng rồi mới lưu; không xóa gì chỉ vì thiếu dòng trong file.', next: [['/programs', 'Xem chương trình đào tạo']] },
]

export default function ImportCatalog() {
  const [kind, setKind] = useState(KINDS[0].id)
  const [file, setFile] = useState(null)
  const [pre, setPre] = useState(null)
  const [done, setDone] = useState(null)
  const [onlyChanged, setOnlyChanged] = useState(true)
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  const cur = KINDS.find(k => k.id === kind)

  const pick = id => { setKind(id); setFile(null); setPre(null); setDone(null); setErr('') }
  const check = async f => {
    setFile(f); setPre(null); setDone(null); setErr(''); setBusy(true)
    try { setPre(await api.upload(`/api/import/catalog?scope=${kind}&dry_run=true`, f)) }
    catch (e) { setErr(e.message) } finally { setBusy(false) }
  }
  const rows = pre ? (onlyChanged ? pre.rows.filter(r => r.action !== 'giữ nguyên') : pre.rows) : []
  const provision = done ? [...new Set([...done.new_section_ids, ...done.lecturer_changed_ids, ...(done.unsynced_section_ids || [])])] : []

  return <>
    <PageHelp id="import-catalog">
      <p>Mỗi loại dữ liệu nhập <b>riêng một file</b>, theo thứ tự: giảng viên → môn học → phân công giảng dạy → phân công đánh giá PI → sinh viên. Chọn mục, tải file mẫu (đã có sẵn dữ liệu hiện tại và sheet tra cứu), điền, chọn lại file: hệ thống kiểm tra trước, chỉ ghi khi bạn bấm "Nhập vào hệ thống".</p>
      <p>Nếu file có lỗi, không dòng nào được ghi. Nhập lại cùng một file là an toàn: dòng đã có ghi "giữ nguyên". File của mục này không dùng cho mục khác.</p>
    </PageHelp>

    <div className="tabs">{KINDS.map(k => <button key={k.id} type="button" className={`tab ${k.id === kind ? 'on' : ''}`} onClick={() => pick(k.id)}>{k.title}</button>)}</div>

    <Card title={`Chuẩn bị file: ${cur.title.replace(/^\d\. /, '')}`}>
      <p className="small">{cur.help}</p>
      <div className="row gap">
        <ActionButton className="btn" onRun={() => api.download(`/api/import/template.xlsx?scope=${kind}`, `Mau_nhap_${kind}.xlsx`)}>Tải file Excel mẫu</ActionButton>
        <FileButton label="Chọn file đã điền (.xlsx)" accept=".xlsx" onPick={check} disabled={busy} />
        {file && <span className="muted small">{file.name}</span>}
      </div>
    </Card>

    {busy && <div className="alert">Đang kiểm tra file…</div>}
    {err && <div className="alert red">{err}</div>}

    {pre && <Card title="Kết quả kiểm tra">
      <Counts counts={pre.counts} />
      {pre.n_errors > 0 ? <>
        <div className="alert red mt">File có {pre.n_errors} lỗi nên chưa thể nhập. Sửa trong Excel rồi chọn lại file.</div>
        <div style={{ maxHeight: 320, overflow: 'auto' }}><table className="tbl compact"><thead><tr><th>Sheet</th><th>Dòng</th><th>Lỗi</th></tr></thead>
          <tbody>{pre.errors.map((e, i) => <tr key={i}><td>{e.sheet}</td><td>{e.row ?? '—'}</td><td>{e.message}</td></tr>)}</tbody></table></div>
      </> : <>
        {pre.new_courses?.length > 0 && <div className="alert amber mt">Sẽ tạo môn học mới: {pre.new_courses.join('; ')}.</div>}
        {pre.warnings?.length > 0 && <div className="alert amber mt"><b>Cảnh báo (ô trống được điền mặc định, sửa lại sau trên hệ thống):</b><ul className="small">{pre.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul></div>}
        {pre.new_accounts > 0 && <div className="alert amber mt">Sẽ tạo {pre.new_accounts} tài khoản giảng viên mới (mật khẩu tạm hiện sau khi nhập).</div>}
        {pre.new_semesters.length > 0 && <div className="alert amber mt">Sẽ tạo thêm học kỳ: {pre.new_semesters.join(', ')} (ngày bắt đầu/kết thúc mặc định, chỉnh lại sau nếu cần).</div>}
        <label className="row gap check mt"><input type="checkbox" checked={onlyChanged} onChange={e => setOnlyChanged(e.target.checked)} /> Chỉ hiện dòng có thay đổi</label>
        <div style={{ maxHeight: 360, overflow: 'auto' }}><table className="tbl compact"><thead><tr><th>Sheet</th><th>Dòng</th><th>Việc làm</th><th>Nội dung</th><th>Chi tiết</th></tr></thead>
          <tbody>{rows.slice(0, SHOWN).map((r, i) => <tr key={i}><td>{r.sheet}</td><td>{r.row}</td>
            <td><span className={`pill ${TONE[r.action] === 'green' ? 'blue' : ''}`}>{r.action}</span></td><td>{r.label}</td><td className="small muted">{r.detail}</td></tr>)}
            {!rows.length && <tr><td colSpan="5" className="muted">Không có dòng nào thay đổi.</td></tr>}</tbody></table></div>
        {(rows.length > SHOWN || pre.truncated) && <p className="muted small">Chỉ hiển thị {SHOWN} dòng đầu; toàn bộ dòng vẫn được xử lý.</p>}
        {!done && <div className="mt"><ActionButton className="btn primary" disabled={!pre.changes} okMsg="Đã nhập dữ liệu" confirm={`Ghi ${pre.changes} thay đổi vào hệ thống?`}
          onRun={async () => { setDone(await api.upload(`/api/import/catalog?scope=${kind}&dry_run=false`, file)) }}>Nhập vào hệ thống ({pre.changes} thay đổi)</ActionButton>
          {!pre.changes && <span className="muted small"> Không có gì mới để nhập.</span>}</div>}
      </>}
    </Card>}

    {done && <Card title="Đã nhập xong">
      <div className="alert green">Đã ghi {done.changes} thay đổi.</div>
      {cur.next.length > 0 && <p>{cur.next.map(([to, label]) => <Link key={to} to={to}>{label}</Link>)}</p>}
      {kind === 'students' && <p className="muted small">Sinh viên mới được ghi danh vào hệ thống; để ghi danh lên Moodle, vào từng lớp và bấm nút đồng bộ Moodle.</p>}
      {done.warnings?.length > 0 && <div className="alert amber mt"><b>Cần bổ sung sau:</b><ul className="small">{done.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul></div>}
      {done.new_courses?.length > 0 && <p className="small">Môn học mới được tạo: {done.new_courses.join('; ')}. Hãy vào mục Học phần bổ sung đề cương và chuẩn đầu ra.</p>}
      {done.accounts?.length > 0 && <Accounts list={done.accounts} />}
      {done.moodle_accounts?.status === 'error' && <div className="alert red mt">Chưa tạo được tài khoản giảng viên trên Moodle: {done.moodle_accounts.message}. Tài khoản sẽ được tạo khi đồng bộ lớp.</div>}
      {(kind === 'teaching' || kind === 'all') && provision.length > 0 && (done.moodle_configured
        ? <Provision ids={provision} auto />
        : <div className="alert amber mt">Chưa cấu hình kết nối Moodle (MOODLE_URL, MOODLE_WS_TOKEN) nên {provision.length} lớp mới chỉ có trên hệ thống; cấu hình xong sẽ đồng bộ ở mục Giảng viên và tài khoản hoặc nhập lại file.</div>)}
    </Card>}
  </>
}
