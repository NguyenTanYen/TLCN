import { useState } from 'react'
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

function Provision({ ids }) {
  const [res, setRes] = useState(null)
  const run = async () => {
    const out = []
    for (const id of ids) {
      try { await api.post(`/api/class-sections/${id}/moodle-provision`); out.push({ id, ok: true }) }
      catch (e) { out.push({ id, ok: false, msg: e.message }) }
    }
    setRes(out)
    return out
  }
  return <div className="mt">
    <ActionButton className="btn" onRun={run} okMsg={r => `Đã đồng bộ ${r.filter(x => x.ok).length}/${r.length} lớp lên Moodle`}>
      Tạo khóa học Moodle cho {ids.length} lớp vừa nhập</ActionButton>
    {res && <ul className="small">{res.filter(x => !x.ok).map(x => <li key={x.id}>Lớp #{x.id}: {x.msg}</li>)}
      {res.every(x => x.ok) && <li>Tất cả đã đồng bộ.</li>}</ul>}
    <p className="muted small">Giảng viên nhập từ Excel chưa có tài khoản Moodle cho tới khi đăng nhập hệ thống lần đầu, lớp của họ sẽ báo lỗi và có thể làm lại sau.</p>
  </div>
}

const KINDS = [
  { id: 'lecturers', title: '1. Giảng viên', help: 'Danh sách giảng viên: mã GV, họ tên, bộ môn. Nhập trước để các bước sau có giảng viên để chọn.', next: [] },
  { id: 'courses', title: '2. Môn học', help: 'Danh sách môn học (mã môn, tên, tín chỉ, tiên quyết, chỉ tiêu CĐR, CTĐT). Nhập trước để phân công có môn để chọn.', next: [['/courses', 'Xem học phần']] },
  { id: 'teaching', title: '3. Phân công giảng dạy', help: 'Giảng viên nào dạy môn nào, lớp học phần nào, học kỳ nào. Mỗi dòng là một lớp học phần (mã lớp, mã môn, năm học dạng 2026-2027, học kỳ 1/2/3, giảng viên). Cần có sẵn giảng viên và môn học. Học kỳ chưa có sẽ được tạo mới và báo ở bước xem trước: kiểm kỹ năm học để không tạo nhầm.', next: [['/sections', 'Xem lớp học phần']] },
  { id: 'assessment', title: '4. Phân công đánh giá PI', help: 'Ai chịu trách nhiệm đo PI ở môn nào trong học kỳ (khác với phân công giảng dạy). Môn khóa luận có thể chọn "Tất cả GV hướng dẫn".', next: [['/pi-plans', 'Xem phân công đo PI']] },
  { id: 'students', title: '5. Sinh viên theo lớp', help: 'Danh sách sinh viên và lớp học phần họ học. Cần có sẵn lớp học phần (bước 3). Chỉ ghi năm học + học kỳ khi một mã lớp có ở nhiều học kỳ; nhập sinh viên không tạo học kỳ mới.', next: [['/sections', 'Xem lớp học phần']] },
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
  const provision = done ? [...new Set([...done.new_section_ids, ...done.lecturer_changed_ids])] : []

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
      {kind === 'teaching' && provision.length > 0 && <Provision ids={provision} />}
    </Card>}
  </>
}
