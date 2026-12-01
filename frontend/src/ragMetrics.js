export const keyOf = (mid, page) => `${mid}:${page}`

export function simulate(pages, cfg, fallback = []) {
  const top = pages.slice(0, cfg.k)
  if (cfg.mode === 'bm25') return top
  if (!top.length) return []
  if (top.some(p => p.cosine == null)) {
    const keep = new Set(fallback.map(s => keyOf(s.material_id, s.page_no)))
    return top.filter(p => keep.has(keyOf(p.material_id, p.page_no)))
  }
  const best = Math.max(...top.map(p => p.cosine))
  if (best < cfg.tau) return []
  return top.filter(p => p.cosine === best || p.cosine >= best - cfg.delta)
}

export function parseCsv(text) {
  const rows = []
  let row = [], cell = '', quoted = false
  const s = text.replace(/^﻿/, '')
  for (let i = 0; i < s.length; i++) {
    const c = s[i]
    if (quoted) {
      if (c === '"') { if (s[i + 1] === '"') { cell += '"'; i++ } else quoted = false } else cell += c
    } else if (c === '"') quoted = true
    else if (c === ',') { row.push(cell); cell = '' }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = '' }
    else if (c !== '\r') cell += c
  }
  if (cell !== '' || row.length) { row.push(cell); rows.push(row) }
  const head = rows.shift() || []
  return rows.filter(r => r.some(x => x !== '')).map(r => Object.fromEntries(head.map((h, i) => [h.trim(), r[i] ?? ''])))
}

const fold = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/đ/g, 'd').trim()
const YES = new Set(['1', 'x', 'd', 'dung', 'co', 'y', 'yes', 'true', 'o'])
const NO = new Set(['0', 's', 'sai', 'khong', 'k', 'n', 'no', 'false'])

export function label(v) {
  const f = fold(v)
  if (YES.has(f)) return 1
  if (NO.has(f)) return 0
  return null
}

export function kappa(pairs) {
  const n = pairs.length
  if (!n) return null
  const agree = pairs.filter(([a, b]) => a === b).length / n
  const pa = pairs.filter(([a]) => a === 1).length / n
  const pb = pairs.filter(([, b]) => b === 1).length / n
  const pe = pa * pb + (1 - pa) * (1 - pb)
  return { n, agree, kappa: pe === 1 ? (agree === 1 ? 1 : 0) : (agree - pe) / (1 - pe) }
}

export function wilson(k, n, z = 1.96) {
  if (!n) return null
  const p = k / n, d = 1 + z * z / n, c = p + z * z / (2 * n)
  const r = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
  return [Math.max(0, (c - r) / d), Math.min(1, (c + r) / d)]
}

export function gold(rows) {
  const rel = new Map(), pairs = [], open = []
  for (const r of rows) {
    const a = label(r.nhan_1), b = label(r.nhan_2), final = label(r.chot)
    if (a != null && b != null) pairs.push([a, b])
    let v = final
    if (v == null && a != null && b != null) { if (a === b) v = a; else open.push(r) }
    if (v == null) continue
    const q = String(r.question_id)
    if (!rel.has(q)) rel.set(q, new Set())
    if (v === 1) rel.get(q).add(keyOf(r.material_id, r.trang))
  }
  return { rel, kappa: kappa(pairs), open }
}

export function evaluate(questions, cfg, rel) {
  let shownTotal = 0, shownRel = 0, answerable = 0, hit = 0, hit1 = 0, negatives = 0, falsePos = 0
  for (const q of questions) {
    const truth = rel.get(String(q.question_id))
    if (!truth) continue
    const shown = simulate(q.pages, cfg, q.shown)
    const keys = shown.map(p => keyOf(p.material_id, p.page_no))
    shownTotal += keys.length
    shownRel += keys.filter(k => truth.has(k)).length
    if (truth.size) {
      answerable++
      if (keys.some(k => truth.has(k))) hit++
      if (keys.length && truth.has(keys[0])) hit1++
    } else {
      negatives++
      if (keys.length) falsePos++
    }
  }
  return { answerable, negatives, hit, hit1, shownTotal, shownRel, falsePos,
    hitRate: answerable ? hit / answerable : null, hit1Rate: answerable ? hit1 / answerable : null,
    precision: shownTotal ? shownRel / shownTotal : null, fpr: negatives ? falsePos / negatives : null,
    hitCi: wilson(hit, answerable), precCi: wilson(shownRel, shownTotal), fprCi: wilson(falsePos, negatives) }
}
