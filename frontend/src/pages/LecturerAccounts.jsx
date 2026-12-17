import { useMemo, useState } from 'react'
import { PageHelp } from '../components/Help'
import { api } from '../api'
import { ActionButton, Badge, Card, Field, Loading, Modal, fold } from '../components/ui'
import { useApi } from '../hooks'
import ExcelImport from '../components/ExcelImport'

function Secret({ info, onClose }) {
  const [copied, setCopied] = useState(false)
  const text = `Tên đăng nhập: ${info.username}\nMật khẩu tạm: ${info.password}`
  const copy = async () => { try { await navigator.clipboard.writeText(text); setCopied(true) } catch { setCopied(false) } }
  return <Modal title={info.title} onClose={onClose}>
    <div className="alert amber">Mật khẩu chỉ hiện <b>một lần</b>. Hãy gửi cho giảng viên và dặn đổi mật khẩu sau khi đăng nhập.</div>
    <pre className="mt" style={{ userSelect: 'all' }}>{text}</pre>
    <div className="row gap mt"><button className="btn primary" onClick={copy}>{copied ? 'Đã sao chép' : 'Sao chép'}</button><button className="btn" onClick={onClose}>Đóng</button></div>
  </Modal>
}

function CredentialsForm({ lec, onClose, onDone }) {
  const [username, setUsername] = useState(lec.username)
  const [password, setPassword] = useState('')
  const [confirmation, setConfirmation] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const name = username.trim().toLowerCase()
  const nameChanged = name !== lec.username.toLowerCase()
  const save = async e => {
    e.preventDefault()
    setError('')
    if (password !== confirmation) {
      setError('Hai lần nhập mật khẩu chưa khớp.')
      return
    }
    setBusy(true)
    try {
      await api.patch(`/api/lecturer-accounts/${lec.id}/credentials`, {
        ...(nameChanged && { username: name }),
        ...(password && { password }),
      })
      onDone()
    } catch (x) { setError(x.message) } finally { setBusy(false) }
  }
  return <Modal title={`Sửa đăng nhập của ${lec.full_name}`} onClose={onClose} busy={busy}>
    <form onSubmit={save}>
      <Field label="Tên đăng nhập" hint="Dùng 2–49 ký tự chữ, số, dấu chấm, gạch dưới hoặc gạch ngang. Bắt đầu bằng chữ hoặc số.">
        <input required maxLength={50} autoComplete="off" value={username} onChange={e => setUsername(e.target.value)} />
      </Field>
      <Field label="Mật khẩu mới" hint="Từ 8 ký tự. Để trống nếu chỉ đổi tên đăng nhập.">
        <input type="password" minLength={8} maxLength={200} autoComplete="new-password" value={password} onChange={e => setPassword(e.target.value)} />
      </Field>
      <Field label="Nhập lại mật khẩu mới">
        <input type="password" required={!!password} autoComplete="new-password" value={confirmation} onChange={e => setConfirmation(e.target.value)} />
      </Field>
      <p className="muted small">Thông tin đăng nhập thay đổi trên hệ thống phân tích. Giảng viên tiếp tục dùng tài khoản hiện có trên Moodle.</p>
      {error && <div className="alert red mt" role="alert">{error}</div>}
      <div className="row gap mt"><button className="btn primary" disabled={busy || (!nameChanged && !password)}>{busy ? 'Đang lưu…' : 'Lưu thay đổi'}</button><button type="button" className="btn" disabled={busy} onClick={onClose}>Hủy</button></div>
    </form>
  </Modal>
}

function LecturerForm({ lec, departments, onClose, onDone }) {
  const isNew = !lec
  const [f, setF] = useState({ lecturer_code: '', full_name: lec?.full_name || '', department: lec?.department || '', email: lec?.email || lec?.contact_email || '', is_active: lec ? !!lec.is_active : true, create_account: true })
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  const set = k => e => setF({ ...f, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  const save = async e => {
    e.preventDefault(); setErr(''); setBusy(true)
    try {
      if (isNew) onDone(await api.post('/api/lecturer-accounts', { lecturer_code: f.lecturer_code.trim(), full_name: f.full_name.trim(), department: f.department || null, email: f.email.trim() || null, create_account: f.create_account }), true)
      else onDone(await api.put(`/api/lecturer-accounts/${lec.id}`, { full_name: f.full_name.trim(), department: f.department, email: f.email.trim() || null, is_active: f.is_active }), false)
    } catch (x) { setErr(x.message) } finally { setBusy(false) }
  }
  return <Modal title={isNew ? 'Thêm giảng viên và cấp tài khoản' : `Sửa giảng viên ${lec.lecturer_code}`} onClose={onClose}>
    <form onSubmit={save}>
      {isNew && <Field label="Mã giảng viên" hint="Cũng là tên đăng nhập (viết thường) trên hệ thống và Moodle. Chữ, số, dấu . _ -"><input required minLength={2} maxLength={20} value={f.lecturer_code} onChange={set('lecturer_code')} /></Field>}
      <Field label="Họ và tên"><input required minLength={2} maxLength={100} value={f.full_name} onChange={set('full_name')} /></Field>
      <Field label="Bộ môn" hint="Giảng viên thuộc bộ môn nào; dùng để nhóm và gợi ý giảng viên khi phân công. Có thể để trống rồi chọn sau."><select value={f.department} onChange={set('department')}><option value="">— chưa chọn —</option>{lec?.department && !(departments || []).includes(lec.department) && <option value={lec.department}>{lec.department} (giá trị cũ)</option>}{(departments || []).map(d => <option key={d} value={d}>{d}</option>)}</select></Field>
      <Field label="Email" hint="Trưởng bộ môn chỉ cấp được cho hồ sơ đã có email do quản lý xác nhận."><input type="email" maxLength={150} value={f.email} onChange={set('email')} /></Field>
      {isNew && <label className="row gap check"><input type="checkbox" checked={f.create_account} onChange={set('create_account')} /> Cấp tài khoản ngay</label>}
      {!isNew && lec.user_id && <label className="row gap check"><input type="checkbox" checked={f.is_active} onChange={set('is_active')} /> Tài khoản đang hoạt động (bỏ chọn để khóa, không cho đăng nhập)</label>}
      {err && <div className="alert red mt">{err}</div>}
      <div className="row gap mt"><button className="btn primary" disabled={busy}>{busy ? 'Đang lưu…' : 'Lưu'}</button><button type="button" className="btn" onClick={onClose}>Hủy</button></div>
    </form>
  </Modal>
}

function moodleNote(m) {
  if (m.status === 'ok') return { ok: true, text: m.suspended ? 'Đã khóa tài khoản Moodle của giảng viên.' : 'Đã mở khóa tài khoản Moodle của giảng viên.' }
  if (m.status === 'none') return { ok: true, text: 'Chưa có tài khoản Moodle cùng tên đăng nhập, không cần đổi bên Moodle.' }
  if (m.status === 'skipped') return { ok: true, text: m.message }
  return { ok: false, text: `Đã đổi trạng thái trên hệ thống nhưng chưa đổi được trên Moodle: ${m.message}` }
}

function accNote(m) {
  if (m.status === 'ok') return { ok: true, text: m.created ? 'Đã tạo tài khoản giảng viên trên Moodle.' : 'Moodle đã có tài khoản cùng tên đăng nhập, dùng lại.' }
  if (m.status === 'skipped') return { ok: true, text: m.message }
  return { ok: false, text: `Đã tạo tài khoản trên hệ thống nhưng chưa tạo được trên Moodle: ${m.message}` }
}

export default function LecturerAccounts({ scoped = false }) {
  const { data, error, loading, reload } = useApi('/api/lecturer-accounts')
  const [q, setQ] = useState('')
  const [form, setForm] = useState(null)
  const [credentialForm, setCredentialForm] = useState(null)
  const [secret, setSecret] = useState(null)
  const [sync, setSync] = useState({})
  const [note, setNote] = useState(null)
  const [dep, setDep] = useState('')
  const departments = useApi('/api/lecturer-accounts/departments').data
  const list = useMemo(() => (data || []).filter(l => (!dep || (dep === '__none' ? !l.department : l.department === dep)) && (!q || fold(`${l.lecturer_code} ${l.full_name} ${l.username || ''} ${l.department || ''}`).includes(fold(q)))), [data, q, dep])
  const noAcc = (data || []).filter(l => !l.user_id).length

  const give = async l => {
    const r = await api.post(`/api/lecturer-accounts/${l.id}/account`, {})
    reload(); setNote(r.moodle_account ? accNote(r.moodle_account) : null)
    if (r.password) setSecret({ title: `Tài khoản của ${l.full_name}`, username: r.username, password: r.password })
    return r
  }
  const reset = async l => {
    const r = await api.post(`/api/lecturer-accounts/${l.id}/reset-password`)
    setSecret({ title: `Mật khẩu mới của ${l.full_name}`, username: r.username, password: r.password })
  }
  const toMoodle = async l => {
    const r = await api.post(`/api/lecturer-accounts/${l.id}/moodle-sync`)
    setSync(s => ({ ...s, [l.id]: r })); reload()
    return r
  }
  const verifyMoodle = async l => {
    const result = await api.post(`/api/lecturer-accounts/${l.id}/moodle-account`)
    setNote(accNote(result)); reload()
    return result
  }

  return <>
    <div className="page-h"><div><h1>{scoped ? 'Tài khoản giảng viên trong bộ môn' : 'Giảng viên và tài khoản'}</h1><p className="muted">{scoped
      ? `${departments?.[0] || 'Bộ môn được giao'} · Cấp tài khoản cho hồ sơ có email do quản lý xác nhận. Moodle xác minh định danh ở bước cấp tài khoản.`
      : 'Cấp và sửa thông tin đăng nhập, khóa tài khoản và đồng bộ lớp của giảng viên lên Moodle.'}</p></div>
      {!scoped && <div className="row gap wrap">
        <ExcelImport scope="lecturer_profiles" label="Nhập hồ sơ chờ cấp" onApplied={reload} />
        <ExcelImport scope="lecturers" label="Nhập và cấp tài khoản ngay" onApplied={reload} />
        <button className="btn primary" onClick={() => setForm({})}>+ Thêm giảng viên</button>
      </div>}</div>
    {note && <div className={`alert ${note.ok ? 'green' : 'red'} mt`}>{note.text}</div>}
    {!scoped && <PageHelp id="lecturer-accounts">
      <p>Tên đăng nhập ban đầu là <b>Mã GV viết thường</b>. Quản trị viên có thể sửa thông tin đăng nhập trên hệ thống. Khi đồng bộ lớp, Moodle tiếp tục dùng tên tài khoản đã được xác định lúc cấp để ghi danh giảng viên.</p>
      <p>Mật khẩu tạm chỉ hiện một lần khi tạo hoặc đặt lại. Nhập phân công hàng loạt ngay tại màn hình “Lớp học phần”.</p>
    </PageHelp>}
    <Loading error={error} loading={loading} />
    {noAcc > 0 && <div className="alert amber">{noAcc} giảng viên chưa được cấp tài khoản.</div>}
    <Card title={`Danh sách giảng viên (${list.length})`} actions={<div className="row gap wrap">{!scoped && <select value={dep} onChange={e => setDep(e.target.value)} aria-label="Lọc theo bộ môn"><option value="">Tất cả bộ môn ({(data || []).length})</option>{(departments || []).map(d => <option key={d} value={d}>{d} ({(data || []).filter(l => l.department === d).length})</option>)}{data?.some(l => !l.department) && <option value="__none">Chưa có bộ môn ({data.filter(l => !l.department).length})</option>}</select>}<input aria-label="Tìm giảng viên" placeholder="Tìm mã, tên, tài khoản…" value={q} onChange={e => setQ(e.target.value)} /></div>}>
      <table className="tbl" aria-label="Danh sách giảng viên"><thead><tr><th className="w-s">Mã GV</th><th className="name-cell">Họ và tên</th><th>Bộ môn</th><th>Tài khoản</th>{!scoped && <th className="w-stt num-c">Lớp</th>}<th>Moodle</th><th className="w-l align-end">Thao tác</th></tr></thead>
        <tbody>{list.map(l => <tr key={l.id}>
          <td className="nowrap"><b>{l.lecturer_code}</b></td><td>{l.full_name}</td><td className="small">{l.department || <Badge tone="amber">Chưa chọn</Badge>}</td>
          <td>{l.user_id ? <>{l.username} {!l.is_active && <Badge tone="red">Đã khóa</Badge>}
            {!scoped && <div className="small muted">{l.email || 'chưa có email'}{l.issued_by && <> · Cấp bởi {l.issued_by}</>}</div>}</>
            : <><Badge tone="amber">Chưa có</Badge>{scoped && !l.has_contact_email && <div className="small muted">Chờ quản lý xác nhận email</div>}</>}</td>
          {!scoped && <td className="num-c">{l.n_sections}</td>}
          <td className="small">{l.moodle_identity_verified != null && <div><Badge tone={l.moodle_identity_verified ? 'green' : 'amber'}>{l.moodle_identity_verified ? 'Đã xác minh tài khoản' : 'Chờ xác minh tài khoản'}</Badge></div>}
            {!scoped && l.n_sections > 0 && <span className="muted">{l.n_moodle}/{l.n_sections} lớp đã gắn Moodle</span>}
            {l.moodle_identity_verified == null && !l.n_sections && <span className="muted">—</span>}
            {sync[l.id] && <div className="small" style={{ color: sync[l.id].n_error ? '#991b1b' : 'var(--muted)' }}>{sync[l.id].skipped ? 'Chưa cấu hình Moodle' : `Vừa đồng bộ ${sync[l.id].n_ok}/${sync[l.id].sections.length}`}
              {sync[l.id].sections.filter(s => s.status === 'error').map(s => <div key={s.section_id}>{s.section_code}: {s.message}</div>)}</div>}</td>
          <td><div className="row gap wrap table-actions">
            {!scoped && <button className="btn sm" onClick={() => setForm(l)}>Sửa</button>}
            {l.moodle_identity_verified != null && !l.moodle_identity_verified && l.is_active &&
              <ActionButton className="btn sm" onRun={() => verifyMoodle(l)}>Thử xác minh Moodle</ActionButton>}
            {!l.user_id ? <ActionButton className="btn sm primary" disabled={scoped && !l.has_contact_email}
              confirm={scoped ? `Cấp tài khoản cho ${l.full_name} theo email đã xác nhận trong hồ sơ?` : undefined}
              onRun={() => give(l)} okMsg="Đã cấp tài khoản trên hệ thống">Cấp tài khoản</ActionButton> : !scoped && <>
              <button className="btn sm" onClick={() => setCredentialForm(l)}>Sửa đăng nhập</button>
              <ActionButton className="btn sm" confirm="Đặt lại mật khẩu? Mật khẩu cũ sẽ mất hiệu lực." onRun={() => reset(l)}>Đặt lại mật khẩu</ActionButton>
              {l.n_sections > 0 && <ActionButton className="btn sm" disabled={!l.is_active || (l.moodle_identity_verified != null && !l.moodle_identity_verified)}
                title="Đồng bộ các lớp được phân công sau khi tài khoản Moodle đã sẵn sàng"
                onRun={() => toMoodle(l)} okMsg={r => r.skipped ? 'Chưa cấu hình kết nối Moodle' : `Đã đồng bộ ${r.n_ok}/${r.sections.length} lớp lên Moodle`}>Đồng bộ lớp lên Moodle</ActionButton>}</>}
          </div></td></tr>)}
          {!list.length && !loading && <tr><td colSpan={scoped ? 6 : 7} className="muted">Không có giảng viên nào.</td></tr>}</tbody></table>
    </Card>
    {form && <LecturerForm lec={form.id ? form : null} departments={departments} onClose={() => setForm(null)}
      onDone={(r, created) => { setForm(null); reload(); setNote(r.moodle ? moodleNote(r.moodle) : r.moodle_account ? accNote(r.moodle_account) : null); if (created && r.password) setSecret({ title: 'Đã tạo giảng viên và tài khoản', username: r.username, password: r.password }) }} />}
    {credentialForm && <CredentialsForm lec={credentialForm} onClose={() => setCredentialForm(null)}
      onDone={() => { setCredentialForm(null); reload(); setNote({ ok: true, text: 'Đã cập nhật thông tin đăng nhập của giảng viên.' }) }} />}
    {secret && <Secret info={secret} onClose={() => setSecret(null)} />}
  </>
}
