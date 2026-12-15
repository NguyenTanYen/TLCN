import { useEffect, useRef, useState } from 'react'
import { Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { auth } from './api'
import { MENUS } from './menus'
import { openMoodle } from './moodle'
import Login from './pages/Login'
import Sections from './pages/Sections'
import ImportCatalog from './pages/ImportCatalog'
import LecturerAccounts from './pages/LecturerAccounts'
import SectionDetail from './pages/SectionDetail'
import QuestionBank from './pages/QuestionBank'
import ExamDetail from './pages/ExamDetail'
import RagCheck from './pages/RagCheck'
import CloResults from './pages/CloResults'
import PiPlans from './pages/PiPlans'
import PloSummary from './pages/PloSummary'
import SystemPage from './pages/SystemPage'
import ClassStats from './pages/ClassStats'
import StudentProfile from './pages/StudentProfile'
import MyCourses from './pages/MyCourses'
import CourseHome from './pages/CourseHome'
import CourseList from './pages/CourseList'
import { ProgramDetail, ProgramList } from './pages/Programs'
import Remedial from './pages/Remedial'
import Guide from './components/Help'
import Home from './pages/Home'
import { DepartmentAdmin, DepartmentOverview } from './pages/Departments'

function useMoodleUrl() {
  const [url, setUrl] = useState('')
  useEffect(() => { fetch('/api/public-config').then(r => r.json()).then(d => setUrl(d.moodle_url || '')).catch(() => {}) }, [])
  return url
}

function UserMenu({ username, name, roleLabel, initials, moodle }) {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)
  useEffect(() => {
    const close = e => { if (ref.current && !ref.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', close)
    return () => document.removeEventListener('mousedown', close)
  }, [])
  return <div className="usermenu" ref={ref}>
    <button className="userchip" aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen(o => !o)}>
      <span className="avatar">{initials}</span>
      <span className="uname"><b>{name}</b>{roleLabel && <small>{roleLabel}</small>}</span>
      <span aria-hidden="true">▾</span>
    </button>
    {open && <div className="menu-pop" role="menu">
      <div className="menu-h"><b>{name}</b><small>{username}{roleLabel && ` · ${roleLabel}`}</small></div>
      {moodle && <a role="menuitem" href={moodle} onClick={e => { e.preventDefault(); setOpen(false); openMoodle('/') }}>↗ Mở Moodle (đúng tài khoản này)</a>}
      <button role="menuitem" onClick={() => { auth.clear(); window.location.assign('/login') }}>Đăng xuất</button>
    </div>}
  </div>
}

function Shell({ user, children }) {
  const moodle = useMoodleUrl()
  const loc = useLocation()
  const [openMenuAt, setOpenMenuAt] = useState(null)
  const open = openMenuAt === loc.key
  const active = ([to, , also = []]) => (to === '/' ? loc.pathname === '/' : loc.pathname.startsWith(to)) || (also || []).some(p => loc.pathname.startsWith(p))
  const groups = MENUS[user.role]
  const current = groups.flatMap(([, items]) => items).find(active)?.[1]
  const name = user.role === 'admin' ? 'Quản trị hệ thống' : user.full_name || user.username
  const roleLabel = { lecturer: 'Giảng viên', department_head: 'Trưởng bộ môn' }[user.role]
  const initials = name.split(' ').filter(Boolean).slice(-2).map(w => w[0]).join('').toUpperCase()
  return (
    <div className="portal">
      <aside className="psb" aria-label="Chức năng">
        <NavLink to="/" className="plogo" aria-label="Trang chủ"><span className="plogo-mark">HCM-UTE</span><small>Đánh giá chuẩn đầu ra</small></NavLink>
        <div className="puser"><span className="avatar">{initials}</span><div><b>{name}</b><small>{user.username}</small>{roleLabel && <small>({roleLabel})</small>}</div></div>
        <button type="button" className="pnav-toggle" aria-expanded={open} aria-controls="portal-navigation"
          onClick={() => setOpenMenuAt(open ? null : loc.key)}>☰ Chức năng{current && <small>{current}</small>}</button>
        <nav id="portal-navigation" className={`pnav${open ? ' expanded' : ''}`} aria-label="Điều hướng chính">
          {groups.map(([g, items]) => <div className="pgroup" key={g} role="group" aria-label={g}>
            <span className="pcap">{g}</span>
            {items.map(m => <NavLink key={m[0]} to={m[0]} title={m[3]} className={() => (active(m) ? 'active' : '')} end={m[0] === '/'}
              onClick={() => setOpenMenuAt(null)}>{m[1]}</NavLink>)}
          </div>)}
        </nav>
      </aside>
      <div className="pmain">
        <header className="ptop">
          <span className="ptitle">Trường Đại học Công nghệ Kỹ thuật TP.HCM</span>
          <UserMenu username={user.username} name={name} roleLabel={roleLabel} initials={initials} moodle={user.role === 'department_head' ? '' : moodle} />
        </header>
        <main className="main">{children}</main>
        <footer className="sitefoot"><div className="sitefoot-in"><span>Hệ thống đánh giá chuẩn đầu ra học phần · Khoa Công nghệ Thông tin, Trường Đại học Công nghệ Kỹ thuật TP.HCM</span><NavLink to="/huong-dan">Hướng dẫn sử dụng</NavLink></div></footer>
      </div>
    </div>
  )
}

export default function App() {
  const user = auth.user()
  if (!auth.token || !user) return <Routes><Route path="*" element={<Login />} /></Routes>
  if (!MENUS[user.role]) {
    auth.clear()
    return <Routes><Route path="*" element={<Login />} /></Routes>
  }
  const admin = user.role === 'admin'
  if (user.role === 'department_head') return <Shell user={user}><Routes>
    <Route path="/" element={<DepartmentOverview />} />
    <Route path="/lecturers" element={<LecturerAccounts scoped />} />
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes></Shell>
  return <Shell user={user}><Routes>
    <Route path="/" element={<Home />} />
    <Route path="/courses" element={admin ? <CourseList /> : <MyCourses />} />
    <Route path="/courses/:id" element={<CourseHome />} />
    <Route path="/programs" element={<ProgramList />} />
    <Route path="/programs/:id" element={<ProgramDetail />} />
    <Route path="/sections" element={<Sections />} />
    {admin && <Route path="/import" element={<ImportCatalog />} />}
    {admin && <Route path="/lecturers" element={<LecturerAccounts />} />}
    {admin && <Route path="/departments" element={<DepartmentAdmin />} />}
    <Route path="/sections/:id" element={<SectionDetail />} />
    <Route path="/sections/:id/clo" element={<CloResults />} />
    <Route path="/sections/:id/stats" element={<ClassStats />} />
    <Route path="/sections/:id/remedial" element={<Remedial />} />
    <Route path="/sections/:cs/students/:sid" element={<StudentProfile />} />
    <Route path="/questions" element={<QuestionBank />} />
    <Route path="/huong-dan" element={<Guide />} />
    <Route path="/exams/:id" element={<ExamDetail />} />
    <Route path="/exams/:id/rag-check" element={<RagCheck />} />
    {admin && <>
      <Route path="/pi-plans" element={<PiPlans />} />
      <Route path="/plo-summary" element={<PloSummary />} />
      <Route path="/system" element={<SystemPage />} />
    </>}
    <Route path="*" element={<Navigate to="/" />} />
  </Routes></Shell>
}
