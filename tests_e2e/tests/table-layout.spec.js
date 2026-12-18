const { test, expect } = require('@playwright/test')

const course = { id: 7, course_code: 'DAWH430784', course_name: 'Kho dữ liệu', clos: [], outlines: [] }
const lecturer = {
  id: 1, lecturer_code: 'GV008', full_name: 'Nguyễn Văn An', user_id: 30, username: 'gv.an',
  is_active: true, n_sections: 2, n_moodle: 1, moodle_identity_verified: true,
  email: 'dia-chi-lien-he-rat-dai.cua-giang-vien@example.test',
}
const question = {
  id: 91, content: 'Phân tích dữ liệu đa chiều và áp dụng mô hình kho dữ liệu '.repeat(8),
  chapter: 'Chương 12', bloom: 'Vận dụng', clos: [], tagged: true,
  options: [{ label: 'A', content: 'Đáp án mẫu', is_correct: true }],
  usage: { n_exams: 3, avg_p: 0.75, avg_di: 0.36 },
}
const program = { id: 1, code: 'KTDL-2026', name: 'Kỹ thuật dữ liệu' }
const result = { n_evaluated: 12, n_achieved: 9, achieved_pct: 75, target_pct: 70, is_achieved: true }
const pages = {
  '/api/public-config': { moodle_url: '' },
  '/api/lecturer-accounts': [lecturer],
  '/api/class-sections': [{ academic_year: '2026-2027', course_id: 7 }],
  '/api/semesters': [{ id: 1, academic_year: '2026-2027' }],
  '/api/courses': [course],
  '/api/courses/7': course,
  '/api/bloom-levels': [],
  '/api/questions/tree': { total: 1, programs: [], untagged: 0 },
  '/api/questions': [question],
  '/api/programs': [program],
  '/api/reports/programs/1/plo-summary': {
    program_result: result,
    plos: [{ ...result, plo_id: 1, plo_code: 'PLO1', n_plans: 2, description: 'Phân tích yêu cầu và xây dựng giải pháp xử lý dữ liệu.' }],
  },
  '/api/exams/4': {
    ...course, id: 4, course_id: 7, class_section_id: 1, section_code: 'DAWH430784_01',
    exam_title: 'Kiểm tra chương 1', exam_type: 'manual', assessment_type: 'process',
    status: 'Analyzed', questions: [], n_attempts: 1, n_absent: 0, max_score: 10,
  },
  '/api/exams/4/students': [{
    attempt_id: 1, student_id: 1, student_code: '23110001', full_name: 'Sinh viên thử',
    source: 'manual', status: 'finished', is_makeup: true, total_score: 8.5, grading_note: 'Đã làm bù theo lịch',
  }],
  '/api/exams/4/sync-runs': [{ id: 1, kind: 'manual', status: 'success', n_attempts: 1, n_absent: 0 }],
}

for (const width of [1440, 390, 320]) {
  test.describe(`Bảng dữ liệu · ${width} px`, () => {
    test.use({ viewport: { width, height: 900 }, isMobile: width < 600, hasTouch: width < 600 })

    test('giữ bảng trong khung, tìm giảng viên và mở chi tiết câu hỏi', async ({ page }, testInfo) => {
      const errors = []
      page.on('pageerror', error => errors.push(error.message))
      await page.addInitScript(() => {
        localStorage.setItem('tlcn_token', 'table-test')
        localStorage.setItem('tlcn_user', JSON.stringify({ username: 'admin.test', role: 'admin' }))
      })
      await page.route('**/api/**', route => {
        const url = new URL(route.request().url())
        const value = url.searchParams.has('untagged') ? [] : pages[url.pathname]
        return route.fulfill({ json: value ?? [], status: value === undefined ? 404 : 200 })
      })

      const checkTable = async (label, region) => {
        const table = page.getByRole('table', { name: label, exact: true })
        await expect(table.locator('tbody tr')).toHaveCount(1)
        expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1)
        const wrapper = page.getByRole('region', { name: region, exact: true })
        if (width < 600) {
          expect(await wrapper.evaluate(e => e.scrollWidth > e.clientWidth)).toBe(true)
          await expect(page.getByText('Vuốt ngang để xem thêm cột')).toBeVisible()
          await wrapper.focus()
          await expect(wrapper).toBeFocused()
        }
        return table
      }

      await page.goto('/lecturers')
      await checkTable('Danh sách giảng viên', 'Cuộn bảng giảng viên')
      const filter = page.getByRole('textbox', { name: 'Tìm giảng viên' })
      await filter.fill('nguyen van an')
      await expect(page.getByText(lecturer.full_name, { exact: true })).toBeVisible()
      await filter.fill('khong co')
      await expect(page.getByText('Không tìm thấy giảng viên.')).toBeVisible()
      await filter.clear()
      await expect(page.getByText(lecturer.full_name, { exact: true })).toBeVisible()
      await page.screenshot({ path: testInfo.outputPath('giang-vien.png') })

      await page.goto('/questions?course=7')
      const questions = await checkTable('Danh sách câu hỏi', 'Cuộn bảng câu hỏi')
      await expect(questions.getByRole('cell', { name: 'Chương 12' })).toHaveCSS('white-space', 'nowrap')
      await expect(questions.getByRole('cell', { name: '0.75' })).toHaveCSS('text-align', 'center')
      await page.screenshot({ path: testInfo.outputPath('cau-hoi.png') })
      await questions.getByRole('button', { name: 'Chi tiết', exact: true }).click()
      await expect(page.getByRole('dialog').getByRole('textbox', { name: 'Nội dung câu hỏi' })).toHaveValue(question.content)
      await page.getByRole('button', { name: 'Đóng', exact: true }).click()

      await page.goto('/plo-summary')
      const results = await checkTable('Kết quả chuẩn đầu ra chương trình', 'Cuộn bảng kết quả chuẩn đầu ra')
      await expect(results.getByRole('cell', { name: '75.00%' })).toHaveCSS('text-align', 'center')
      await page.screenshot({ path: testInfo.outputPath('chuan-dau-ra.png') })

      await page.goto('/exams/4?step=results&view=students')
      const scores = page.getByRole('table', { name: 'Điểm từng sinh viên' })
      await expect(scores.getByRole('cell', {name: '8.5', exact: true})).toHaveCSS('text-align', 'center')
      await expect(scores.getByRole('cell', { name: 'Làm bù', exact: true })).toBeVisible()
      await expect(scores.getByRole('cell', {name: 'Đã làm bù theo lịch'})).toBeVisible()
      await page.getByRole('button', { name: 'Nhật ký', exact: true }).click()
      await expect(page.getByRole('table', { name: 'Nhật ký xử lý bài kiểm tra' }).getByText('Thành công')).toBeVisible()
      expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1)
      expect(errors).toEqual([])
    })
  })
}
