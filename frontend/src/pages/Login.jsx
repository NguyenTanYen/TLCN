import { useEffect, useState } from 'react'
import { api, auth } from '../api'

const DEMO = [['gv.son', 'Gv@123456', 'Giảng viên'], ['admin', 'Admin@123', 'Quản trị']]

export default function Login() {
  const [f, setF] = useState({ username: '', password: '' })
  const [err, setErr] = useState('')
  const [demo, setDemo] = useState(import.meta.env.DEV)
  useEffect(() => { fetch('/api/public-config').then(r => r.json()).then(d => d.demo_mode && setDemo(true)).catch(() => {}) }, [])
  const submit = async e => {
    e.preventDefault(); setErr('')
    try { const r = await api.post('/api/auth/login', f); auth.set(r.access_token, r.user); window.location.assign('/') }
    catch (ex) { setErr(ex.message) }
  }
  return (
    <div className="login-bg">
      <header className="login-head">
        <h1>Hệ thống hỗ trợ kiểm tra, đánh giá</h1>
        <p>và phân tích mức độ đạt chuẩn đầu ra</p>
      </header>
      <form className="login" onSubmit={submit}>
        <h2>Đăng nhập</h2>
        <p className="login-sub">Dùng tài khoản được cấp riêng cho hệ thống này</p>
        <label className="field"><span>Tên đăng nhập</span><input autoFocus value={f.username} onChange={e => setF({ ...f, username: e.target.value })} /></label>
        <label className="field"><span>Mật khẩu</span><input type="password" value={f.password} onChange={e => setF({ ...f, password: e.target.value })} /></label>
        {err && <div className="alert red">{err}</div>}
        <button className="btn primary block">Đăng nhập</button>
        <p className="muted hint">Dành cho <b>giảng viên / quản trị viên</b>. Từ Moodle, bấm nút <b>Phân tích CĐR</b> để vào thẳng không cần đăng nhập lại.
          Sinh viên làm bài và xem kết quả phân tích trên Moodle.</p>
        {demo && <div className="demo">
          <small className="muted">Tài khoản minh họa:</small>
          {DEMO.map(([u, p, r]) => <button type="button" key={u} className="chip" onClick={() => setF({ username: u, password: p })}>{r}: {u}</button>)}
        </div>}
      </form>
      <footer className="login-foot">Đồ án sinh viên Khoa Công nghệ Thông tin. Đây không phải cổng thông tin đào tạo của Trường.</footer>
    </div>
  )
}
