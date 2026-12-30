import { Fragment, useState } from 'react'
import { PageHelp } from '../components/Help'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { api, auth } from '../api'
import { ActionButton, Badge, Card, Crumbs, Field, Loading, Modal, TableScroll, Tabs, fold } from '../components/ui'
import { useApi } from '../hooks'
import ExcelImport from '../components/ExcelImport'
import ProgramOutcomes from '../components/ProgramOutcomes'

const GROUP_VI = { 1: 'Kiến thức', 2: 'Kỹ năng', 3: 'Mức tự chủ và trách nhiệm', 4: 'Nhóm 4' }

export function ProgramList() {
  const list = useApi('/api/programs')
  const isAdmin = auth.user()?.role === 'admin'
  const [form, setForm] = useState(null)
  return <>
    <div className="page-h"><div><h1>Chương trình đào tạo</h1>
      <p className="muted">Mỗi chương trình đào tạo gồm các chuẩn đầu ra chương trình (PLO), chỉ báo đo (PI), danh sách học phần theo học kỳ và bảng học phần – PI cho biết môn nào góp phần đo PI nào.</p></div>
      {isAdmin && <div className="row gap wrap"><ExcelImport scope="program" onApplied={list.reload} />
        <button className="btn primary" onClick={() => setForm({})}>+ CTĐT mới</button></div>}</div>
    <PageHelp id="programs"><p>Chương trình đào tạo (CTĐT) là chương trình học của một ngành. Bấm vào một chương trình để xem chuẩn đầu ra chương trình (PLO), chỉ báo (PI) và các học phần.</p></PageHelp>
    <Loading {...list} />
    {list.data?.length > 0 && <Card>
      <TableScroll label="Cuộn bảng chương trình đào tạo"><table className="tbl"><thead><tr><th className="w-stt">STT</th><th>Mã CTĐT</th><th>Tên chương trình</th><th className="c">Mã ngành</th><th className="num-c">Khóa</th>
        <th className="num-c">PLO</th><th className="num-c">PI</th><th className="num-c">HP của khoa</th><th className="num-c">HP khoa khác</th><th className="num-c">Tổng TC</th><th className="c">Thao tác</th></tr></thead>
        <tbody>{list.data.map((p, i) => <tr key={p.id}><td className="w-stt">{i + 1}</td><td className="nowrap"><Link to={`/programs/${p.id}`}><b>{p.code}</b></Link></td>
          <td className="text-cell"><Link to={`/programs/${p.id}`}>{p.name}</Link>{p.name_en && <div className="muted small">{p.name_en}</div>}</td><td className="c">{p.major_code || '—'}</td><td className="num-c">{p.cohort_year || '—'}</td>
          <td className="num-c">{p.n_plos}</td><td className="num-c">{p.n_pis}</td><td className="num-c">{p.n_courses}</td><td className="num-c">{p.n_external_courses}</td><td className="num-c">{p.total_credits || '—'}</td>
          <td className="c nowrap"><Link className="btn sm primary" to={`/programs/${p.id}`}>Xem CTĐT</Link> <Link className="btn sm" to={`/programs/${p.id}?tab=courses`}>Học phần</Link></td></tr>)}</tbody></table></TableScroll>
    </Card>}
    {form && <ProgramForm p={form} onClose={() => setForm(null)} onSaved={() => { setForm(null); list.reload() }} />}
  </>
}

export function ProgramDetail() {
  const { id } = useParams()
  const [sp, setSp] = useSearchParams()
  const tab = sp.get('tab') || 'plo'
  const prog = useApi(`/api/programs/${id}`)
  const isAdmin = auth.user()?.role === 'admin'
  const [edit, setEdit] = useState(null)
  const p = prog.data
  if (!p) return <Loading {...prog} />
  return <>
    <div className="page-h"><div><Crumbs items={[['/programs', 'Chương trình đào tạo'], [null, p.code]]} />
      <h1>{p.name} <small className="muted">({p.code})</small></h1>
      <p className="muted">{[p.name_en, p.major_code && `Mã ngành ${p.major_code}`, p.level, p.faculty, p.cohort_year && `Áp dụng từ khóa ${p.cohort_year}`,
        p.total_credits && `${p.total_credits} tín chỉ`, p.decision_no && `QĐ ${p.decision_no}`].filter(Boolean).join(' · ')}</p></div>
      {isAdmin && <button className="btn" onClick={() => setEdit('program')}>Sửa thông tin CTĐT</button>}</div>
    <Tabs value={tab} onChange={t => setSp({ tab: t })} tabs={[['plo', `Chuẩn đầu ra (${p.plos.length} PLO)`], ['courses', `Học phần (${p.courses.filter(c => !c.is_external).length} của khoa · ${p.courses.filter(c => c.is_external).length} khoa khác)`], ['matrix', 'Ma trận học phần – PI'], ['info', 'Mục tiêu']]} />
    {tab === 'plo' && <PloTab p={p} isAdmin={isAdmin} onEdit={setEdit} />}
    {tab === 'courses' && <CoursesTab p={p} />}
    {tab === 'matrix' && <>
      <MatrixTab p={p} isAdmin={isAdmin} reload={prog.reload} />
      {isAdmin && <ProgramOutcomes key={p.id} program={p} onApplied={prog.reload} />}
    </>}
    {tab === 'info' && <Card title="Mục tiêu chung">{p.objective ? <p style={{ lineHeight: 1.6 }}>{p.objective}</p> : <p className="muted">Chưa có.</p>}
      <p className="muted small">Chỉ tiêu đạt CĐR CTĐT: {p.target_pct}%</p></Card>}
    {edit === 'program' && <ProgramForm p={p} onClose={() => setEdit(null)} onSaved={() => { setEdit(null); prog.reload() }} />}
    {edit && edit !== 'program' && <PloForm plo={edit} onClose={() => setEdit(null)} onSaved={() => { setEdit(null); prog.reload() }} />}
  </>
}

function PloTab({ p, isAdmin, onEdit }) {
  const groups = [...new Set(p.plos.map(x => x.group_no))].sort()
  return <Card>
    <TableScroll label="Cuộn bảng chuẩn đầu ra"><table className="tbl banded"><thead><tr><th>CĐR</th><th>Nội dung</th><th>Trình độ NL</th><th>Phân loại</th><th>Chỉ tiêu</th><th>Chỉ số PI (trình độ năng lực)</th>{isAdmin && <th>Thao tác</th>}</tr></thead>
      <tbody>{groups.map(g => <Fragment key={g}>
        <tr className="band-sem"><td colSpan={isAdmin ? 7 : 6}>{GROUP_VI[g] || `Nhóm ${g}`}</td></tr>
        {p.plos.filter(x => x.group_no === g).map(x => <tr key={x.id}>
          <td className="c nowrap"><b>{x.plo_code}</b></td><td className="wrap-cell">{x.description}</td><td className="c">{x.competency_level ?? '—'}</td><td className="c">{x.plo_type || '—'}</td><td className="c">{x.target_pct}%</td>
          <td>{x.pis.length ? x.pis.map(pi => <div key={pi.id} className="pi-line"><b>{pi.pi_code}</b>{pi.competency_level ? ` (${pi.competency_level})` : ''}: {pi.description}
            {pi.courses && <span className="small muted"> · {pi.courses.split(',').length} học phần</span>}</div>) : <span className="muted">Chưa khai báo PI</span>}</td>
          {isAdmin && <td className="c"><button className="btn sm" onClick={() => onEdit(x)}>Sửa</button></td>}
        </tr>)}</Fragment>)}</tbody></table></TableScroll>
  </Card>
}

const credits = list => list.reduce((n, c) => n + Number(c.credits || 0), 0)

function CourseTable({ bands, withUnit }) {
  const cols = withUnit ? 11 : 10
  let n = 0
  return <div className="scroll tall fix"><table className="tbl banded"><thead><tr><th className="w-stt">STT</th><th>Mã học phần</th><th>Tên học phần</th><th className="num-c">Số TC</th><th className="num-c">LT</th><th className="num-c">TH</th><th>Khối kiến thức</th>
    {withUnit && <th>Đơn vị quản lý</th>}<th>Học phần tiên quyết</th><th className="num-c">CLO</th><th className="num-c">Lớp HP</th></tr></thead>
    <tbody>{bands.map(b => <Fragment key={b.title}>
      <tr className="band-sem"><td colSpan={cols}>{b.title}</td></tr>
      {[['Bắt buộc', b.list.filter(c => !c.is_elective)], ['Tự chọn', b.list.filter(c => c.is_elective)]].filter(([, l]) => l.length).map(([name, l]) => <Fragment key={name}>
        <tr className="band-grp"><td colSpan={cols}>{name}</td></tr>
        {l.map(c => <tr key={c.id}><td className="w-stt">{++n}</td><td className="c nowrap"><Link to={`/courses/${c.id}`}>{c.course_code}</Link></td>
          <td className="text-cell"><Link to={`/courses/${c.id}`}>{c.course_name}</Link></td><td className="num-c">{c.credits}</td>
          <td className="num-c">{c.credits_theory ?? '—'}</td><td className="num-c">{c.credits_theory != null ? c.credits_practice ?? 0 : '—'}</td><td>{c.knowledge_block || '—'}</td>
          {withUnit && <td>{c.managing_unit}</td>}<td className="c">{c.prerequisites || '—'}</td><td className="num-c">{c.n_clos || 0}</td><td className="num-c">{c.n_sections || 0}</td></tr>)}
        {name === 'Bắt buộc' && <tr className="band-sum"><td colSpan={3}>Cộng tín chỉ bắt buộc trong bảng</td><td className="num-c">{credits(l)}</td><td colSpan={cols - 4} /></tr>}
      </Fragment>)}
    </Fragment>)}</tbody></table></div>
}

function CoursesTab({ p }) {
  const own = p.courses.filter(c => !c.is_external)
  const ext = p.courses.filter(c => c.is_external)
  const sems = [...new Set(own.map(c => c.semester_no ?? null))].sort((a, b) => (a ?? 99) - (b ?? 99))
  return <>
    <Card title={`Học phần do khoa quản lý (${own.length})`}>
      <CourseTable bands={sems.map(s => ({ title: s ? `Học kỳ ${s}` : 'Chưa phân học kỳ', list: own.filter(c => (c.semester_no ?? null) === s) }))} />
    </Card>
    {ext.length > 0 && <Card title={`Học phần do đơn vị khác quản lý (${ext.length})`}>
      <p className="muted small">Các học phần này do Phòng Đào tạo bố trí và khoa/bộ môn khác phụ trách giảng dạy. Khoa CNTT không lập CLO, không lấy minh chứng đo PI tại khoa; chỉ giữ để thể hiện đủ CTĐT và ma trận học phần – PI.</p>
      <CourseTable withUnit bands={[{ title: 'Học phần của đơn vị khác', list: ext }]} />
    </Card>}
  </>
}

function MatrixTab({ p, isAdmin, reload }) {
  const pis = p.plos.flatMap(x => x.pis.map(pi => ({ ...pi, plo_code: x.plo_code })))
  const lv = {}
  p.pi_matrix.forEach(m => { lv[`${m.course_id}:${m.pi_id}`] = m.level || '•' })
  const [cell, setCell] = useState(null)
  const [q, setQ] = useState('')
  const words = fold(q).split(/\s+/).filter(Boolean)
  const courses = p.courses.filter(c => pis.some(pi => lv[`${c.id}:${pi.id}`]) || isAdmin)
    .filter(c => words.every(w => fold(`${c.course_code} ${c.course_name}`).includes(w)))
  return <Card title="Ma trận học phần đáp ứng PI (Phụ lục II)" actions={<span className="muted small">I/R/M: Giới thiệu/Củng cố/Thành thạo · 1–6: trình độ năng lực{isAdmin ? ' · bấm ô để sửa' : ''}</span>}>
    <input className="mb" style={{ width: 320 }} value={q} onChange={e => setQ(e.target.value)} placeholder="Lọc học phần theo mã hoặc tên…" />
    <div className="scroll tall"><table className="tbl compact mx"><thead><tr><th className="sticky-col">Học phần</th>
      {p.plos.map(x => <th key={x.id} colSpan={x.pis.length || 1} style={{ textAlign: 'center' }}>{x.plo_code}</th>)}</tr>
      <tr><th className="sticky-col" />{p.plos.map(x => x.pis.length ? x.pis.map(pi => <th key={pi.id} className="rot" title={pi.description}>{pi.pi_code}</th>) : <th key={x.id} />)}</tr></thead>
      <tbody>{courses.map(c => <tr key={c.id}><td className="sticky-col"><Link to={`/courses/${c.id}`}>{c.course_code}</Link> <small className="muted">{c.course_name.slice(0, 28)}</small>{c.is_external && <Badge tone="amber">Khoa khác</Badge>}</td>
        {p.plos.map(x => x.pis.length ? x.pis.map(pi => { const v = lv[`${c.id}:${pi.id}`]; return <td key={pi.id} className={`c ${isAdmin ? 'edit' : ''}`}
          onClick={() => isAdmin && setCell({ c, pi, v })}>{v && <span className={`lvl ${/^[IRM]$/.test(v) ? v : 'n'}`}>{v}</span>}</td> }) : <td key={x.id} />)}</tr>)}</tbody></table></div>
    {cell && <Modal title={`${cell.c.course_code} – ${cell.pi.pi_code}`} onClose={() => setCell(null)}>
      <p className="small">{cell.pi.description}</p>
      <div className="row gap wrap">{['I', 'R', 'M', '1', '2', '3', '4', '5', '6', ''].map(v => <ActionButton key={v || 'x'} className={`btn sm ${cell.v === v ? 'primary' : ''}`}
        onRun={async () => { await api.put(`/api/courses/${cell.c.id}/pi-levels`, { pi_id: cell.pi.id, level: v || null }); setCell(null); reload() }}>{v || 'Bỏ ánh xạ'}</ActionButton>)}</div>
    </Modal>}
  </Card>
}

function ProgramForm({ p, onClose, onSaved }) {
  const keys = ['code', 'name', 'name_en', 'major_code', 'faculty', 'cohort_year', 'total_credits', 'decision_no', 'objective', 'target_pct']
  const [f, setF] = useState(Object.fromEntries(keys.map(k => [k, p[k] ?? (k === 'target_pct' ? 75 : '')])))
  const num = v => (v === '' || v === null ? null : Number(v))
  const body = () => ({ ...f, cohort_year: num(f.cohort_year), total_credits: num(f.total_credits), target_pct: Number(f.target_pct),
    ...Object.fromEntries(['name_en', 'major_code', 'faculty', 'decision_no', 'objective'].map(k => [k, f[k] || null])) })
  const inp = (k, label, cls) => <Field label={label}><input className={cls} value={f[k]} onChange={e => setF({ ...f, [k]: e.target.value })} /></Field>
  return <Modal title={p.id ? `Sửa CTĐT ${p.code}` : 'Thêm chương trình đào tạo'} onClose={onClose} wide>
    <div className="grid3">{inp('code', 'Mã CTĐT')}{inp('name', 'Tên CTĐT')}{inp('name_en', 'Tên tiếng Anh')}{inp('major_code', 'Mã ngành')}{inp('faculty', 'Khoa quản lý')}
      {inp('cohort_year', 'Áp dụng từ khóa', 'num')}{inp('total_credits', 'Tổng tín chỉ', 'num')}{inp('decision_no', 'Quyết định ban hành')}{inp('target_pct', 'Chỉ tiêu đạt CĐR CTĐT (%)', 'num')}</div>
    <Field label="Mục tiêu chung"><textarea rows={4} value={f.objective} onChange={e => setF({ ...f, objective: e.target.value })} /></Field>
    <div className="row"><span className="grow" /><ActionButton className="btn primary" disabled={f.code.trim().length < 2 || f.name.trim().length < 2} okMsg="Đã lưu CTĐT"
      onRun={async () => { p.id ? await api.put(`/api/programs/${p.id}`, body()) : await api.post('/api/programs', body()); onSaved() }}>Lưu</ActionButton></div>
  </Modal>
}

function PloForm({ plo, onClose, onSaved }) {
  const [f, setF] = useState({ description: plo.description, target_pct: plo.target_pct })
  return <Modal title={`CĐR ${plo.plo_code}`} onClose={onClose}>
    <Field label="Nội dung"><textarea rows={4} value={f.description} onChange={e => setF({ ...f, description: e.target.value })} /></Field>
    <Field label="Chỉ tiêu (%)"><input type="number" value={f.target_pct} onChange={e => setF({ ...f, target_pct: e.target.value })} /></Field>
    <div className="row"><span className="grow" /><ActionButton className="btn primary" okMsg="Đã lưu"
      onRun={async () => { await api.put(`/api/plos/${plo.id}`, { description: f.description, target_pct: Number(f.target_pct) }); onSaved() }}>Lưu</ActionButton></div>
  </Modal>
}
