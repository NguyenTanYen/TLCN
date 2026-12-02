import assert from 'node:assert/strict'
import { test } from 'node:test'
import { evaluate, gold, kappa, label, parseCsv, simulate, wilson } from '../src/ragMetrics.js'

const near = (a, b, eps = 1e-3) => assert.ok(Math.abs(a - b) < eps, `${a} != ${b}`)
const pg = (n, cosine) => ({ material_id: 1, page_no: n, cosine })
const CFG = { mode: 'gate', k: 3, tau: 0.55, delta: 0.15 }

test('Wilson: 8/10 cho 0,490–0,943 và không vượt [0,1]', () => {
  const [lo, hi] = wilson(8, 10)
  near(lo, 0.490); near(hi, 0.943)
  assert.equal(wilson(0, 0), null)
  assert.equal(wilson(5, 5)[1], 1)
})

test('kappa: tính tay 10 cặp (po=0,8; pe=0,5) ra 0,6', () => {
  const pairs = [[1, 1], [1, 1], [1, 1], [1, 1], [0, 0], [0, 0], [0, 0], [0, 0], [1, 0], [0, 1]]
  near(kappa(pairs).kappa, 0.6)
  assert.equal(kappa([[1, 1], [1, 1]]).kappa, 1)
  assert.equal(kappa([]), null)
})

test('nhãn: chấp nhận 1/x/đúng/co và 0/sai/khong, bỏ qua ô trống', () => {
  for (const v of ['1', 'x', 'Đúng', 'co', 'YES']) assert.equal(label(v), 1, v)
  for (const v of ['0', 'sai', 'Không', 'no']) assert.equal(label(v), 0, v)
  assert.equal(label(''), null)
  assert.equal(label('?'), null)
})

test('cổng: bỏ cả câu khi cos cao nhất < τ, giữ trang trong biên δ của trang tốt nhất', () => {
  const pages = [pg(1, 0.70), pg(2, 0.62), pg(3, 0.50)]
  assert.deepEqual(simulate(pages, CFG).map(p => p.page_no), [1, 2])
  assert.deepEqual(simulate(pages, { ...CFG, tau: 0.75 }), [])
  assert.deepEqual(simulate(pages, { ...CFG, k: 1 }).map(p => p.page_no), [1])
  assert.deepEqual(simulate(pages, { ...CFG, mode: 'bm25' }).map(p => p.page_no), [1, 2, 3])
  assert.deepEqual(simulate(pages, { ...CFG, mode: 'bm25', k: 1 }).map(p => p.page_no), [1])
})

test('thiếu cosine (máy không có embedding): giữ đúng các trang hệ thống đã gợi ý', () => {
  const pages = [pg(1, null), pg(2, null)]
  assert.deepEqual(simulate(pages, CFG, [{ material_id: 1, page_no: 2 }]).map(p => p.page_no), [2])
})

const SHEET = `question_id,cau,material_id,trang,nhan_1,nhan_2,chot
1,1,1,1,1,1,
1,1,1,2,0,0,
1,1,1,3,0,1,0
2,2,1,1,0,0,
2,2,1,2,0,0,
3,3,1,1,1,0,
3,3,1,2,0,0,`

test('gold: hai người trùng thì lấy nhãn đó, lệch thì cần cột chot, câu chưa thống nhất được báo riêng', () => {
  const g = gold(parseCsv(SHEET))
  assert.deepEqual([...g.rel.get('1')], ['1:1'])
  assert.equal(g.rel.get('2').size, 0)
  assert.equal(g.open.length, 1)
  assert.equal(g.open[0].question_id, '3')
  assert.equal(g.kappa.n, 7)
})

test('parseCsv: dấu phẩy, ngoặc kép và xuống dòng trong ô, BOM', () => {
  const rows = parseCsv('﻿a,b\r\n"x, y","dòng 1\ndòng ""2"""\r\n')
  assert.deepEqual(rows, [{ a: 'x, y', b: 'dòng 1\ndòng "2"' }])
})

test('evaluate: Hit@K, Hit@1, độ chính xác và FPR trên câu không có trang trả lời', () => {
  const g = gold(parseCsv(SHEET))
  const pages = [pg(1, 0.70), pg(2, 0.62), pg(3, 0.50)]
  const qs = [{ question_id: 1, pages, shown: [] }, { question_id: 2, pages, shown: [] }]
  const r = evaluate(qs, CFG, g.rel)
  assert.equal(r.answerable, 1); assert.equal(r.negatives, 1)
  assert.equal(r.hit, 1); assert.equal(r.hit1, 1)
  assert.equal(r.shownTotal, 4); assert.equal(r.shownRel, 1)
  near(r.precision, 0.25); assert.equal(r.fpr, 1)
  // ngưỡng cao: câu âm không còn bị gợi ý nhưng câu có đáp án cũng mất
  const strict = evaluate(qs, { ...CFG, tau: 0.75 }, g.rel)
  assert.equal(strict.hit, 0); assert.equal(strict.fpr, 0)
})

test('evaluate: câu chưa có nhãn nào thì không tính', () => {
  const g = gold(parseCsv(SHEET))
  const r = evaluate([{ question_id: 99, pages: [pg(1, 0.9)], shown: [] }], CFG, g.rel)
  assert.equal(r.answerable + r.negatives, 0)
  assert.equal(r.hitRate, null)
})
