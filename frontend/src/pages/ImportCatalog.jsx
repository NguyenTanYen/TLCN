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

export default function ImportCatalog() {
  const [file, setFile] = useState(null)
  const [pre, setPre] = useState(null)
  const [done, setDone] = useState(null)
  const [onlyChanged, setOnlyChanged] = useState(true)
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)

  const check = async f => {
    setFile(f); setPre(null); setDone(null); setErr(''); setBusy(true)
    try { setPre(await api.upload('/api/import/catalog?dry_run=true', f)) }
    catch (e) { setErr(e.message) } finally { setBusy(false) }
  }
  const rows = pre ? (onlyChanged ? pre.rows.filter(r => r.action !== 'giữ nguyên') : pre.rows) : []

  return <>
    <PageHelp id="import-catalog">
      <p>Nhập hàng loạt <b>giảng viên, môn học, lớp học phần, phân công và danh sách sinh viên</b> từ một file Excel. Tải file mẫu (đã có sẵn dữ liệu hiện tại), điền thêm rồi chọn lại file: hệ thống kiểm tra trước, chỉ ghi vào cơ sở dữ liệu khi bạn bấm "Nhập vào hệ thống".</p>
      <p>Ở sheet "Lớp học phần" và "Phân công", gõ <b>mã môn</b> hoặc <b>mã giảng viên</b> thì tên tự hiện; có thể chỉ gõ tên giảng viên, mã sẽ được tra giúp. Sheet "Sinh viên" ghi danh sinh viên vào lớp học phần theo mã lớp. Nếu file có lỗi, không dòng nào được ghi.</p>
    </PageHelp>

    <Card title="1. Chuẩn bị file">
      <div className="row gap">
        <ActionButton className="btn" onRun={() => api.download('/api/import/template.xlsx', 'Mau_nhap_du_lieu.xlsx')}>Tải file Excel mẫu</ActionButton>
        <FileButton label="Chọn file đã điền (.xlsx)" accept=".xlsx" onPick={check} disabled={busy} />
        {file && <span className="muted small">{file.name}</span>}
      </div>
      <p className="muted small">Nhập lại cùng một file nhiều lần là an toàn: dòng đã có sẽ ghi "giữ nguyên".</p>
    </Card>

    {busy && <div className="alert">Đang kiểm tra file…</div>}
    {err && <div className="alert red">{err}</div>}

    {pre && <Card title="2. Kết quả kiểm tra">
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
          onRun={async () => { setDone(await api.upload('/api/import/catalog?dry_run=false', file)) }}>Nhập vào hệ thống ({pre.changes} thay đổi)</ActionButton>
          {!pre.changes && <span className="muted small"> Không có gì mới để nhập.</span>}</div>}
      </>}
    </Card>}

    {done && <Card title="3. Đã nhập xong">
      <div className="alert green">Đã ghi {done.changes} thay đổi.</div>
      <p><Link to="/sections">Xem lớp học phần</Link> · <Link to="/courses">Xem học phần</Link> · <Link to="/pi-plans">Xem phân công đo PI</Link></p>
      {pre.counts['Sinh viên'] && <p className="muted small">Sinh viên mới được ghi danh vào hệ thống; để ghi danh lên Moodle, vào từng lớp và bấm nút đồng bộ Moodle.</p>}
      {[...new Set([...done.new_section_ids, ...done.lecturer_changed_ids])].length > 0 &&
        <Provision ids={[...new Set([...done.new_section_ids, ...done.lecturer_changed_ids])]} />}
    </Card>}
  </>
}
