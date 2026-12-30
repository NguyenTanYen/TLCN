import { useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api, coursesLabel } from '../api'
import { Badge, Card, Crumbs, FileButton, Loading, Stat, Tabs, useToast } from '../components/ui'
import { useApi } from '../hooks'
import { evaluate, gold, keyOf, parseCsv, simulate } from '../ragMetrics'

const pct = v => (v == null ? '—' : `${(100 * v).toFixed(0)}%`)
const ci = c => (c ? `${(100 * c[0]).toFixed(0)}–${(100 * c[1]).toFixed(0)}%` : '')
const PAGE = 40

function Chunks({ csId }) {
  const [mid, setMid] = useState(null)
  const [offset, setOffset] = useState(0)
  const [open, setOpen] = useState(null)
  const d = useApi(`/api/class-sections/${csId}/rag/chunks?offset=${offset}&limit=${PAGE}${mid ? `&material_id=${mid}` : ''}`)
  const cur = d.data?.material_id
  return <>
    <p className="muted small mt0">Mỗi tài liệu được đọc từng trang rồi cắt thành các chunk (đoạn 100–800 ký tự, giữ tiêu đề mục). BM25 và embedding đều tìm trên các chunk này, kết quả được gộp lại theo trang.
      Trang chỉ có ảnh quét được nhận dạng chữ (OCR tiếng Việt) trước khi cắt, nên có thể còn lỗi dấu hoặc ký tự.</p>
    <Loading {...d} />
    {d.data && <table className="tbl"><thead><tr><th>Tài liệu</th><th>Trạng thái</th><th className="num-c">Trang</th><th className="num-c">Chunk</th>
      <th className="num-c">Ký tự TB (min–max)</th><th className="num-c">Chunk rỗng</th><th className="num-c">Trang quét chưa đọc được</th><th className="num-c">Đã embedding</th></tr></thead>
      <tbody>{d.data.materials.map(m => <tr key={m.id} className={m.id === cur ? 'sel' : ''} style={{ cursor: 'pointer' }} onClick={() => { setMid(m.id); setOffset(0); setOpen(null) }}>
        <td><b>{m.title}</b><div className="muted small">{m.file_name}</div></td>
        <td>{m.status === 'ready' ? <Badge tone="green">Đã nạp</Badge> : <Badge tone="amber" >{m.status}</Badge>}{m.error && <div className="muted small">{m.error}</div>}</td>
        <td className="num-c">{m.n_pages ?? '—'}</td><td className="num-c">{m.n_chunks}</td>
        <td className="num-c">{m.chars_mean} ({m.chars_min}–{m.chars_max})</td><td className="num-c">{m.n_empty_chunks}</td>
        <td className="num-c">{m.n_scanned_pages}</td><td className="num-c">{m.n_embedded}/{m.n_chunks}</td></tr>)}</tbody></table>}
    {d.data && !d.data.materials.length && <div className="alert">Lớp chưa có học liệu.</div>}
    {d.data?.chunks.length > 0 && <>
      <div className="row gap mt"><b>Chunk {d.data.offset + 1}–{d.data.offset + d.data.chunks.length} / {d.data.total}</b>
        <button className="btn sm" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}>← Trước</button>
        <button className="btn sm" disabled={offset + PAGE >= d.data.total} onClick={() => setOffset(offset + PAGE)}>Sau →</button></div>
      <table className="tbl"><thead><tr><th className="num-c">Trang</th><th>Mục (tiêu đề)</th><th className="num-c">Ký tự</th><th>Nội dung chunk</th></tr></thead>
        <tbody>{d.data.chunks.map(c => {
          const k = `${c.page_no}:${c.seq}`
          return <tr key={k} onClick={() => setOpen(open === k ? null : k)} style={{ cursor: 'pointer' }}>
            <td className="num-c">{c.page_no}</td>
            <td>{c.title || <span className="muted">(không có tiêu đề)</span>}{c.kind !== 'text' && <> <Badge tone="blue">{c.kind === 'figure' ? 'hình' : c.kind === 'table' ? 'bảng' : c.kind}</Badge></>}
              {c.is_code && <> <Badge tone="gray">mã</Badge></>}</td>
            <td className="num-c">{c.n_chars}</td>
            <td className="small">{open === k ? <>{c.body}{c.vlm_desc && <div className="muted">Mô tả hình: {c.vlm_desc}</div>}</> : <>{c.body.slice(0, 160)}{c.body.length > 160 ? '…' : ''}</>}</td></tr>
        })}</tbody></table></>}
  </>
}

function Pages({ q, shown, labels }) {
  const keys = new Set(shown.map(p => keyOf(p.material_id, p.page_no)))
  const rel = labels?.rel.get(String(q.question_id))
  return <div className="small">
    {q.pages.slice(0, 6).map(p => {
      const k = keyOf(p.material_id, p.page_no), on = keys.has(k)
      return <div key={k} style={{ opacity: on ? 1 : 0.55, margin: '2px 0' }}>
        <b>{on ? '●' : '○'}</b> #{p.rank} · {p.material_title} – tr.{p.page_no} {p.title && <span className="muted">· {p.title.slice(0, 50)}</span>}
        <span className="muted"> [BM25 {p.bm25 ?? '—'} · cos {p.cosine ?? '—'}{p.found_by === 'embedding' ? ' · chỉ embedding' : ''}]</span>
        {p.verdict === 'ok' && <> <Badge tone="green">GV: đúng</Badge></>}
        {p.verdict === 'reject' && <> <Badge tone="gray">GV: đã bỏ</Badge></>}
        {rel && (rel.has(k) ? <> <Badge tone="green">nhãn: đúng</Badge></> : <> <Badge tone="gray">nhãn: sai</Badge></>)}
      </div>
    })}
    {!q.pages.length && <span className="muted">Không có trang ứng viên.</span>}
  </div>
}

function Controls({ cfg, setCfg, base }) {
  const set = (k, v) => setCfg({ ...cfg, [k]: v })
  return <div className="row gap wrap" style={{ alignItems: 'center' }}>
    <label>Cách chạy <select value={cfg.mode} onChange={e => set('mode', e.target.value)}>
      <option value="gate">BM25 + cổng cosine (như hệ thống)</option><option value="bm25">BM25 thuần (không cổng)</option></select></label>
    <label>Số trang tối đa K = {cfg.k} <input type="range" min="1" max="5" value={cfg.k} onChange={e => set('k', +e.target.value)} /></label>
    {cfg.mode === 'gate' && <>
      <label>Ngưỡng cosine τ = {cfg.tau.toFixed(2)} <input type="range" min="0.2" max="0.8" step="0.01" value={cfg.tau} onChange={e => set('tau', +e.target.value)} /></label>
      <label>Biên δ = {cfg.delta.toFixed(2)} <input type="range" min="0.02" max="0.4" step="0.01" value={cfg.delta} onChange={e => set('delta', +e.target.value)} /></label></>}
    <button className="btn sm ghost" onClick={() => setCfg(base)}>↺ Cấu hình hệ thống</button>
  </div>
}

function Results({ data, cfg, setCfg, base, labels }) {
  const rows = data.questions.map(q => ({ q, shown: simulate(q.pages, cfg, q.shown) }))
  const withPages = rows.filter(r => r.shown.length).length
  const total = rows.reduce((a, r) => a + r.shown.length, 0)
  const ok = rows.reduce((a, r) => a + r.shown.filter(p => p.verdict === 'ok').length, 0)
  const noCos = data.questions.some(q => q.mode === 'lexical')
  return <>
    <p className="muted small mt0">Mỗi dòng là một câu: ● là trang được gợi ý theo cấu hình đang chọn, ○ là trang ứng viên còn lại (xếp theo BM25). Kéo thanh để xem ngưỡng ảnh hưởng thế nào đến số câu có gợi ý.</p>
    <Controls cfg={cfg} setCfg={setCfg} base={base} />
    {noCos && <div className="alert mt">Máy chủ chưa có embedding nên chưa có điểm cosine; cổng cosine không mô phỏng được (giữ kết quả của cổng từ khóa).</div>}
    <div className="mt" style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit,minmax(150px,1fr))' }}>
      <Stat label="Câu có gợi ý" value={`${withPages}/${rows.length}`} />
      <Stat label="Tổng trang gợi ý" value={total} />
      <Stat label="Trang GV xác nhận đúng" value={ok} sub="trong các trang đang hiển thị" />
    </div>
    <table className="tbl mt"><thead><tr><th className="num-c">Câu</th><th>Câu hỏi và đáp án đúng</th><th>Trang ứng viên</th></tr></thead>
      <tbody>{rows.map(({ q, shown }) => <tr key={q.question_id}>
        <td className="num-c">{q.question_no}</td>
        <td className="small">{q.content.slice(0, 160)}<div className="muted">Đáp án: {q.correct.join(' | ').slice(0, 120)}</div></td>
        <td><Pages q={q} shown={shown} labels={labels} />{!shown.length && q.pages.length > 0 && <Badge tone="amber">không gợi ý</Badge>}</td></tr>)}</tbody></table>
  </>
}

function Measure({ examId, data, cfg, setCfg, base, labels, setLabels }) {
  const toast = useToast()
  const m = labels ? evaluate(data.questions, cfg, labels.rel) : null
  const sweep = useMemo(() => labels ? [0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65].map(tau => ({ tau, r: evaluate(data.questions, { ...cfg, mode: 'gate', tau }, labels.rel) })) : [], [labels, data, cfg.k, cfg.delta])
  const bm = labels ? { top1: evaluate(data.questions, { ...cfg, mode: 'bm25', k: 1 }, labels.rel), topk: evaluate(data.questions, { ...cfg, mode: 'bm25' }, labels.rel) } : null
  const load = async file => {
    const rows = parseCsv(await file.text())
    if (!rows.length || !('nhan_1' in rows[0])) { toast('Không đúng phiếu gán nhãn: thiếu cột nhan_1 / nhan_2', 'red'); return }
    const g = gold(rows)
    setLabels(g)
    toast(`Đã đọc ${rows.length} dòng nhãn`)
  }
  const row = (name, r) => <tr key={name}><td>{name}</td><td className="num-c">{pct(r.hitRate)} <span className="muted small">({ci(r.hitCi)})</span></td><td className="num-c">{pct(r.hit1Rate)}</td>
    <td className="num-c">{pct(r.precision)} <span className="muted small">({ci(r.precCi)})</span></td><td className="num-c">{pct(r.fpr)} <span className="muted small">{r.negatives ? `(${ci(r.fprCi)})` : ''}</span></td></tr>
  return <>
    <p className="muted small mt0">Hai người gán nhãn độc lập (cột nhan_1, nhan_2: 1 = trang giúp giải thích vì sao đáp án đúng, 0 = không) trên phiếu tải ở bên dưới, mà không xem điểm của hệ thống. Sau đó tải phiếu đã điền lên đây.
      Phiếu gồm các trang ứng viên của hệ thống cộng vài trang embedding xếp cao nhưng không được gợi ý, trộn lẫn; mỗi dòng có liên kết mở đúng trang trên Moodle – hãy mở trang để xét, đừng chỉ đọc đoạn trích.
      Trang không nằm trong phiếu được tính là không liên quan. Số đo này tính trên kết quả thô của mô hình: trang GV đã bấm "Sai" vẫn nằm trong phiếu. Dữ liệu chỉ được xử lý ngay trên trình duyệt, không lưu vào hệ thống.</p>
    <div className="row gap">
      <button className="btn" onClick={() => api.download(`/api/exams/${examId}/rag/label-sheet`, 'phieu_gan_nhan.csv')}>⬇ Tải phiếu gán nhãn (CSV)</button>
      <FileButton label="⬆ Tải phiếu đã điền" accept=".csv,text/csv" className="btn primary" onPick={load} />
      {labels && <button className="btn ghost" onClick={() => setLabels(null)}>Bỏ nhãn</button>}
    </div>
    {!labels && <div className="alert mt">Chưa có nhãn nên chưa có số liệu đo. Hệ thống không tự suy ra đúng/sai.</div>}
    {labels && <>
      <div className="mt" style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit,minmax(160px,1fr))' }}>
        <Stat label="Hệ số κ giữa hai người" value={labels.kappa ? labels.kappa.kappa.toFixed(2) : '—'} sub={labels.kappa ? `${(100 * labels.kappa.agree).toFixed(0)}% trùng nhãn trên ${labels.kappa.n} cặp` : 'chưa có cặp nhãn'}
          tone={labels.kappa && labels.kappa.kappa >= 0.6 ? 'green' : 'red'} />
        <Stat label="Câu có trang đúng" value={m.answerable} sub="theo nhãn chốt" />
        <Stat label="Câu không có trang trả lời" value={m.negatives} sub="dùng đo tỉ lệ gợi ý sai" />
        <Stat label="Nhãn chưa thống nhất" value={labels.open.length} sub="hai người khác nhau, chưa điền cột chot" tone={labels.open.length ? 'red' : ''} />
      </div>
      {labels.kappa && labels.kappa.kappa < 0.6 && <div className="alert red mt">κ dưới 0,6: hai người chưa thống nhất đủ, số liệu bên dưới chưa đáng tin. Cần họp lại tiêu chí gán nhãn.</div>}
      <Controls cfg={cfg} setCfg={setCfg} base={base} />
      <table className="tbl mt"><thead><tr><th>Cấu hình</th><th className="num-c">Câu có trang đúng được gợi ý (Hit@K)</th><th className="num-c">Trang đầu đúng</th>
        <th className="num-c">Độ chính xác (trang đúng / trang gợi ý)</th><th className="num-c">Câu không có đáp án vẫn bị gợi ý (FPR)</th></tr></thead>
        <tbody>{row(`Cấu hình đang chọn (${cfg.mode === 'bm25' ? 'BM25 thuần' : `cổng τ=${cfg.tau.toFixed(2)}, δ=${cfg.delta.toFixed(2)}`}, K=${cfg.k})`, m)}
          {row(`BM25 thuần, K=${cfg.k}`, bm.topk)}{row('BM25 thuần, chỉ trang đầu', bm.top1)}
          {row(`Cấu hình hệ thống (τ=${base.tau}, δ=${base.delta}, K=${base.k})`, evaluate(data.questions, base, labels.rel))}</tbody></table>
      <h4>Quét ngưỡng cosine τ (K và δ như đang chọn)</h4>
      <table className="tbl"><thead><tr><th className="num-c">τ</th><th className="num-c">Hit@K</th><th className="num-c">Độ chính xác</th><th className="num-c">FPR</th></tr></thead>
        <tbody>{sweep.map(({ tau, r }) => <tr key={tau}><td className="num-c">{tau.toFixed(2)}</td><td className="num-c">{pct(r.hitRate)}</td><td className="num-c">{pct(r.precision)}</td><td className="num-c">{pct(r.fpr)}</td></tr>)}</tbody></table>
      <p className="muted small">Khoảng trong ngoặc là khoảng tin cậy 95% (Wilson). Với ít câu hỏi, khoảng này rộng: không nên kết luận hơn mức nó cho phép.</p>
    </>}
  </>
}

export default function RagCheck() {
  const { id } = useParams()
  const e = useApi(`/api/exams/${id}`)
  const check = useApi(`/api/exams/${id}/rag/check`)
  const [tab, setTab] = useState('results')
  const [cfg, setCfg] = useState(null)
  const [labels, setLabels] = useState(null)
  const base = check.data && { mode: 'gate', k: check.data.settings.pages, tau: check.data.settings.min_similarity, delta: check.data.settings.page_margin }
  const cur = cfg || base
  return <div>
    {e.data && <Crumbs items={[['/courses', coursesLabel()], [`/courses/${e.data.course_id}`, e.data.course_code], [`/sections/${e.data.class_section_id}`, e.data.section_code],
      [`/exams/${e.data.id}`, `Bài kiểm tra #${e.data.id}`], [null, 'Kiểm chứng truy xuất']]} />}
    <h2>Kiểm chứng truy xuất học liệu</h2>
    <Tabs value={tab} onChange={setTab} tabs={[['results', 'Kết quả từng câu'], ['chunks', 'Chunk của tài liệu'], ['measure', 'Đo kết quả (nhãn của người)']]} />
    <Card>
      {tab === 'chunks' && e.data && <Chunks csId={e.data.class_section_id} />}
      {tab !== 'chunks' && <Loading {...check} />}
      {tab === 'results' && check.data && <Results data={check.data} cfg={cur} setCfg={setCfg} base={base} labels={labels} />}
      {tab === 'measure' && check.data && <Measure examId={id} data={check.data} cfg={cur} setCfg={setCfg} base={base} labels={labels} setLabels={setLabels} />}
    </Card>
  </div>
}
