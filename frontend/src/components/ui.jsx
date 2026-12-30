import { createContext, useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

export const ploLabel = c => (/^PLO/i.test(String(c || '')) ? c : `PLO ${c}`)

export function Card({ title, actions, children, className = '' }) {
  return (
    <section className={`card ${className}`}>
      {(title || actions) && <header className="card-h">
        {title && <h3>{title}</h3>}
        {actions && <div className="card-actions">{actions}</div>}
      </header>}
      <div className="card-b">{children}</div>
    </section>
  )
}

export function TableScroll({ label, children }) {
  return <>
    <p className="table-scroll-hint muted small">Vuốt ngang để xem thêm cột</p>
    <div className="table-wrap" role="region" aria-label={label} tabIndex={0}>{children}</div>
  </>
}

export function Stat({ label, value, sub, tone }) {
  return <div className={`stat ${tone || ''}`}><div className="stat-l">{label}</div><div className="stat-v">{value}</div>{sub && <div className="stat-s">{sub}</div>}</div>
}

export const Badge = ({ tone = 'gray', children }) => <span className={`badge ${tone}`}>{children}</span>

export function publicationStatus({ publish_flag, moodle_results_state }) {
  if (moodle_results_state === 'failed') return [publish_flag ? 'Công bố chưa đồng bộ' : 'Thu hồi chưa đồng bộ', 'red']
  if (moodle_results_state === 'partial') return ['Moodle chỉ nhận một phần kết quả', 'amber']
  if (moodle_results_state === 'synced') return publish_flag ? ['Moodle đã nhận công bố', 'green'] : ['Moodle đã nhận thu hồi', 'gray']
  return publish_flag ? ['Công bố chưa được Moodle xác nhận', 'amber'] : ['Đang bảo lưu kết quả', 'gray']
}

export const Achieved = ({ ok }) => ok === null || ok === undefined
  ? <Badge>Chưa đo</Badge> : ok ? <Badge tone="green">Đạt</Badge> : <Badge tone="red">Không đạt</Badge>

export function Loading({ error, loading }) {
  if (error) return <div className="alert red">{error}</div>
  if (loading) return <div className="muted pad">Đang tải…</div>
  return null
}

export function Modal({ title, onClose, children, wide, size, busy = false }) {
  const hid = useId()
  const dialog = useRef(null)
  useLayoutEffect(() => {
    const node = dialog.current
    const trigger = document.activeElement
    node.showModal()
    return () => {
      node.close()
      if (trigger instanceof HTMLElement && trigger.isConnected) trigger.focus({ preventScroll: true })
    }
  }, [])
  const wrapTab = e => {
    if (e.key !== 'Tab') return
    const controls = [...e.currentTarget.querySelectorAll('a[href], button, input, select, textarea, [tabindex]')]
      .filter(el => el.tabIndex >= 0 && !el.matches(':disabled') && el.getClientRects().length)
    const edge = e.shiftKey ? controls.at(0) : controls.at(-1)
    if (edge && document.activeElement === edge) {
      e.preventDefault()
      const next = e.shiftKey ? controls.at(-1) : controls.at(0)
      next.focus()
    }
  }
  return (
    <dialog ref={dialog} className="modal-bg" aria-labelledby={hid}
      onCancel={e => { e.preventDefault(); e.stopPropagation(); if (!busy) onClose() }}
      onKeyDown={wrapTab}
      onMouseDown={e => { if (!busy && e.target === e.currentTarget) onClose() }}>
      <div className={`modal ${wide ? 'wide' : size || ''}`}>
        <header className="card-h"><h3 id={hid}>{title}</h3><button type="button" className="btn ghost" aria-label="Đóng" disabled={busy} onClick={onClose}>✕</button></header>
        <div className="card-b">{children}</div>
      </div>
    </dialog>
  )
}

export function Field({ label, children, hint, group }) {
  if (group) return <fieldset className="field"><legend>{label}</legend>{children}{hint && <small className="muted">{hint}</small>}</fieldset>
  return <label className="field"><span>{label}</span>{children}{hint && <small className="muted">{hint}</small>}</label>
}

export function FileButton({ label, accept, onPick, className = 'btn primary', disabled }) {
  const ref = useRef(null)
  return <>
    <button type="button" className={className} disabled={disabled} onClick={() => ref.current?.click()}>{label}</button>
    <input ref={ref} type="file" accept={accept} hidden onChange={e => { const f = e.target.files[0]; e.target.value = ''; f && onPick(f) }} />
  </>
}

const ToastCtx = createContext(() => {})
export function ToastProvider({ children }) {
  const [items, setItems] = useState([])
  const push = useCallback((msg, tone = 'green') => {
    const id = Math.random()
    setItems(x => [...x, { id, msg, tone }])
    setTimeout(() => setItems(x => x.filter(i => i.id !== id)), 4500)
  }, [])
  return <ToastCtx.Provider value={push}>{children}<div className="toasts" role="status" aria-live="polite">{items.map(i => <div key={i.id} className={`toast ${i.tone}`}>{i.msg}</div>)}</div></ToastCtx.Provider>
}
export const useToast = () => useContext(ToastCtx)

export function ActionButton({ onRun, children, className = 'btn', okMsg, disabled, title, confirm }) {
  const toast = useToast()
  const [busy, setBusy] = useState(false)
  const [asking, setAsking] = useState(false)
  const run = async () => {
    if (disabled || busy) return
    setAsking(false)
    setBusy(true)
    try { const r = await onRun(); if (okMsg) toast(typeof okMsg === 'function' ? okMsg(r) : okMsg) }
    catch (e) { toast(e.message, 'red') } finally { setBusy(false) }
  }
  if (asking) return (
    <span className="confirm-inline" role="alertdialog" aria-label="Xác nhận">
      <span className="small">{confirm}</span>{' '}
      <button type="button" className={className} disabled={disabled || busy} onClick={run}>Xác nhận</button>{' '}
      <button type="button" className="btn sm ghost" onClick={() => setAsking(false)}>Hủy</button>
    </span>
  )
  return (
    <button type="button" className={className} disabled={busy || disabled} title={title}
      onClick={() => confirm ? setAsking(true) : run()}>{busy ? 'Đang xử lý…' : children}</button>
  )
}

export function pClass(p) {
  if (p === null || p === undefined) return ''
  p = Number(p); return p > 0.85 || p < 0.25 ? 'warn' : 'ok'
}
export function diClass(di) {
  if (di === null || di === undefined) return ''
  di = Number(di); return di < 0 ? 'bad' : di < 0.2 ? 'warn' : di < 0.3 ? 'mid' : 'ok'
}

export function ProgramPicker({ programs, pid, setPid }) {
  return <Field label="Chương trình đào tạo"><select value={pid || ''} onChange={e => setPid(e.target.value)}>
    {programs?.map(p => <option key={p.id} value={p.id}>{p.code} – {p.name}{p.cohort_year ? ` (khóa ${p.cohort_year})` : ''}</option>)}</select></Field>
}

export function Crumbs({ items }) {
  return <nav className="crumb" aria-label="Đường dẫn">{items.filter(Boolean).map(([to, label], i) => <span key={i}>{i > 0 && <span className="sep"> › </span>}
    {to ? <Link to={to}>{label}</Link> : <span>{label}</span>}</span>)}</nav>
}

export function Flow({ steps, extra }) {
  return <div className="flow-wrap"><ol className="flow" role={steps.some(s => s?.tab) ? 'tablist' : undefined}>{steps.filter(Boolean).map((s, i) => {
    const body = <><span className="flow-n" aria-hidden="true">{s.done && !s.on ? '✓' : i + 1}</span><span className="flow-t"><b>{s.label}</b>{s.sub && <small>{s.sub}</small>}</span></>
    return <li key={i} className={`${s.done ? 'done' : ''} ${s.on ? 'on' : ''}`}>
      {s.to ? <Link className="flow-b" to={s.to}>{body}</Link>
        : <button type="button" className="flow-b" role={s.tab ? 'tab' : undefined} aria-selected={s.tab ? !!s.on : undefined} onClick={s.onClick}>{body}</button>}</li>
  })}</ol>{extra && <div className="flow-x">{extra}</div>}</div>
}

export const fold = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase()

export function Combo({ items, value, onChange, code, text, placeholder, allowEmpty = false, disabled, noun }) {
  const label = x => `${x[code]} – ${x[text]}`
  const cur = (items || []).find(x => String(x.id) === String(value))
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState('')
  const [hi, setHi] = useState(0)
  const box = useRef(null)
  const [pos, setPos] = useState(null)
  useEffect(() => {
    if (!open) return
    const place = () => { const r = box.current?.getBoundingClientRect(); if (r) { const w = Math.min(Math.max(r.width, 440), window.innerWidth - 16); setPos({ left: Math.max(8, Math.min(r.left, window.innerWidth - w - 8)), top: r.bottom + 2, width: w }) } }
    const off = e => { if (box.current && !box.current.contains(e.target)) setOpen(false) }
    place()
    document.addEventListener('mousedown', off)
    window.addEventListener('scroll', place, true); window.addEventListener('resize', place)
    return () => { document.removeEventListener('mousedown', off); window.removeEventListener('scroll', place, true); window.removeEventListener('resize', place) }
  }, [open])
  const words = fold(q).split(/\s+/).filter(Boolean)
  const exact = fold(q).trim()
  const list = (items || []).filter(x => { const t = fold(`${label(x)} ${x.department || ''}`); return words.every(w => t.includes(w)) })
    .sort((x, y) => (fold(y[code]) === exact) - (fold(x[code]) === exact)).slice(0, 200)
  const rows = allowEmpty ? [null, ...list] : list
  const pick = x => { onChange(x ? String(x.id) : ''); setOpen(false); setQ('') }
  const settle = () => {
    const hit = exact && (items || []).find(x => fold(x[code]) === exact)
    if (hit) pick(hit); else { setOpen(false); setQ('') }
  }
  const key = e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setOpen(true); setHi(h => Math.min(h + 1, rows.length - 1)) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setHi(h => Math.max(h - 1, 0)) }
    else if (e.key === 'Enter') { if (open && rows.length) { e.preventDefault(); pick(rows[hi]) } }
    else if (e.key === 'Escape') { if (open) { e.stopPropagation(); setOpen(false); setQ('') } }
  }
  return <div className="combo" ref={box}>
    <input role="combobox" aria-expanded={open} aria-autocomplete="list" disabled={disabled}
      value={open ? q : cur ? label(cur) : ''} placeholder={cur ? label(cur) : placeholder}
      onFocus={() => { setOpen(true); setQ(''); setHi(0) }} onClick={() => setOpen(true)} onBlur={settle}
      onChange={e => { setQ(e.target.value); setOpen(true); setHi(0) }} onKeyDown={key} />
    {open && pos && <ul className="combo-list" role="listbox" style={pos}>
      {rows.map((x, i) => <li key={x ? x.id : '_'} role="option" aria-selected={x ? String(x.id) === String(value) : !value}
        className={`${i === hi ? 'hi' : ''} ${x && String(x.id) === String(value) ? 'sel' : ''}`}
        onMouseEnter={() => setHi(i)} onMouseDown={e => { e.preventDefault(); pick(x) }}>
        {x ? <><b>{x[code]}</b> – {x[text]}</> : <span className="muted">{placeholder}</span>}</li>)}
      {!list.length && <li className="muted empty">Không có {noun} khớp "{q}"</li>}
    </ul>}
  </div>
}

export const CourseSelect = ({ courses, placeholder = '— chọn môn học —', ...p }) =>
  <Combo {...p} items={courses} code="course_code" text="course_name" placeholder={placeholder} noun="học phần" />

export const LecturerSelect = ({ lecturers, placeholder = '— gõ mã hoặc tên giảng viên —', ...p }) =>
  <Combo {...p} items={lecturers} code="lecturer_code" text="full_name" placeholder={placeholder} noun="giảng viên" />

export function Tabs({ tabs, value, onChange }) {
  return <div className="tabs" role="tablist">{tabs.filter(Boolean).map(([k, l, dis]) =>
    <button key={k} role="tab" aria-selected={value === k} className={value === k ? 'on' : ''} disabled={dis} onClick={() => onChange(k)}>{l}</button>)}</div>
}
