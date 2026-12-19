const { setTimeout: delay } = require('node:timers/promises')
const { test, expect, devices } = require('@playwright/test')

const section = {
  id: 1, course_id: 7, course_code: 'DAWH430784', course_name: 'Kho dữ liệu',
  section_code: 'DAWH430784_01', semester_id: 3, semester: 'HKI 26–27',
  lecturer: 'Giảng viên thử', n_students: 55, moodle_course_id: 14,
}
const students = Array.from({ length: 55 }, (_, index) => ({
  id: index + 1, full_name: `Nguyễn Minh An ${index + 1}`, student_code: String(23110001 + index),
  class_name: '22KTDL', program_id: index ? 1 : null, program_code: index ? 'KTDL-2026' : null, status: 'active',
}))

for (const [name, options] of [
  ['máy tính 1440×900', { viewport: { width: 1440, height: 900 } }],
  ['máy tính bảng 768×1024', { viewport: { width: 768, height: 1024 }, hasTouch: true }],
  ['điện thoại 390×664', {
    viewport: devices['iPhone 13'].viewport, isMobile: true, hasTouch: true, deviceScaleFactor: 3,
  }],
  ['điện thoại nhỏ 320×640', { viewport: { width: 320, height: 640 }, isMobile: true, hasTouch: true }],
]) {
  test.describe(name, () => {
    test.use(options)

    test('giữ điều hướng lớp và quay lại đúng dòng sinh viên', async ({ page }, testInfo) => {
      const errors = []
      page.on('pageerror', error => errors.push(error.message))
      await page.addInitScript(() => {
        localStorage.setItem('tlcn_token', 'section-test')
        localStorage.setItem('tlcn_user', JSON.stringify({ username: 'gv.test', role: 'lecturer' }))
      })
      const exams = [
        { id: 10, exam_title: 'Bài giữa kỳ', status: 'absent' },
        { id: 11, exam_title: 'Bài cuối kỳ', status: 'absent' },
      ]
      const data = {
        '/api/public-config': { moodle_url: '' },
        '/api/class-sections': [section],
        '/api/class-sections/1/exams': [],
        '/api/class-sections/1/students': students,
        '/api/class-sections/1/programs': [{ id: 1, code: 'KTDL-2026' }, { id: 2, code: 'CNTT-2026' }],
        '/api/class-sections/1/clo-results': {
          has_data: true,
          course_result: { n_evaluated: 55, n_achieved: 42, achieved_pct: 76.36, target_pct: 70, is_achieved: true },
          clos: [{ clo_id: 1, clo_code: 'G1.1', description: 'Phân tích mô hình dữ liệu đa chiều',
            n_achieved: 42, n_evaluated: 55, achieved_pct: 76.36, target_pct: 70, is_achieved: true }],
        },
        '/api/class-sections/1/improvement-actions': [],
        '/api/courses/7': { clos: [] },
        '/api/courses/7/clo-trend': { semesters: [], clos: [] },
        '/api/class-sections/1/remedial': { exams, chapters: [], questions: [], students: [], selected: [10] },
        '/api/class-sections/1/remedial-exams': [],
        '/api/class-sections/1/process-grades': {
          components: [{ id: 10, exam_title: 'Bài giữa kỳ', raw_max: 10 }],
          weights: [{ exam_id: 10, weight_pct: 100 }],
          unavailable_exam_ids: [], students: [], minimum_components: 1,
          final_exams: [
            { id: 11, exam_title: 'Project cuối kỳ', raw_max: 10 },
            { id: 12, exam_title: 'Bài kiểm tra cuối kỳ', raw_max: 10 },
          ],
        },
      }
      await page.route('**/api/**', async route => {
        const path = new URL(route.request().url()).pathname
        const filename = {
          '/api/class-sections/1/process-grades.xlsx': 'Diem_qua_trinh.xlsx',
          '/api/class-sections/1/final-grades/12.xlsx': 'Diem_cuoi_ky.xlsx',
        }[path]
        if (filename) return route.fulfill({
          headers: { 'content-disposition': `attachment; filename="${filename}"` },
          body: 'Excel fixture',
        })
        const match = path.match(/^\/api\/class-sections\/1\/students\/(\d+)\/profile$/)
        if (match) {
          const id = Number(match[1])
          return route.fulfill({ json: { student: students[id - 1], exams, review: [], prev_id: id - 1, next_id: id + 1, position: id, n_students: students.length } })
        }
        if (path.endsWith('/students')) await delay(120)
        return route.fulfill({ json: data[path] ?? [], status: Object.hasOwn(data, path) ? 200 : 404 })
      })

      const navigation = page.getByRole('navigation', { name: 'Các mục của lớp học phần' })
      const studentTab = navigation.getByRole('link', { name: /^Sinh viên/ })
      const active = name => expect(navigation.getByRole('link', { name })).toHaveAttribute('aria-current', 'page')
      const fit = async () => {
        await expect(page.getByRole('heading', { name: 'Lớp DAWH430784_01', exact: true })).toHaveCount(1)
        expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1)
        const sizes = await navigation.getByRole('link').evaluateAll(links => links.map(link => ({
          width: link.clientWidth, content: link.scrollWidth, height: link.clientHeight, top: link.offsetTop,
        })))
        expect(sizes.every(size => size.content <= size.width + 1 && size.height >= 41)).toBe(true)
        expect(Math.max(...sizes.map(size => size.width)) - Math.min(...sizes.map(size => size.width))).toBeLessThanOrEqual(1)
        const width = options.viewport.width
        expect(new Set(sizes.map(size => size.top)).size).toBe(width <= 360 ? 4 : width <= 700 ? 2 : 1)
      }

      await page.goto('/sections/1?tab=students')
      await expect(studentTab).toHaveText('Sinh viên (55)')
      await navigation.getByRole('link', { name: 'Chuẩn đầu ra' }).click()
      await expect(page.getByRole('heading', { name: 'Kết quả chuẩn đầu ra của lớp', exact: true })).toBeVisible()
      await active('Chuẩn đầu ra')
      await fit()
      await page.screenshot({ path: testInfo.outputPath('chuan-dau-ra.png') })
      await page.getByRole('tab', { name: /Kế hoạch đánh giá/ }).click()
      await expect(page).toHaveURL(/\/clo\?tab=bm6a$/)
      await page.reload()
      await expect(page.getByText('Bảng kế hoạch kiểm tra, đánh giá mức độ đạt cho từng CĐR môn học')).toBeVisible()
      await active('Chuẩn đầu ra')
      await fit()
      await navigation.getByRole('link', { name: 'Ôn tập' }).click()
      await expect(page.getByRole('heading', { name: 'Ôn tập theo chương' })).toBeVisible()
      await active('Ôn tập')
      await fit()
      await expect(page.getByRole('heading', { name: 'Ôn tập theo chương' })).toBeInViewport()
      await page.screenshot({ path: testInfo.outputPath('on-tap.png') })
      await page.goBack()
      await active('Chuẩn đầu ra')
      await page.goForward()
      await active('Ôn tập')
      await navigation.getByRole('link', { name: 'Điểm quá trình' }).click()
      await expect(page.getByRole('heading', { name: 'Tỷ trọng điểm quá trình' })).toBeVisible()
      await expect(page.getByRole('button', { name: 'Xuất điểm quá trình' })).toHaveCount(0)
      await expect(navigation.getByRole('link').last()).toHaveText('Xuất bảng điểm')
      await expect(navigation.getByRole('link').nth(-2)).toHaveText('Ôn tập')
      await navigation.getByRole('link', { name: 'Xuất bảng điểm' }).click()
      await active('Xuất bảng điểm')
      await page.reload()
      await active('Xuất bảng điểm')
      const processExport = page.getByRole('button', { name: 'Xuất điểm quá trình' })
      const finalExport = page.getByRole('button', { name: 'Xuất điểm cuối kỳ' })
      await expect(processExport).toBeEnabled()
      await expect(finalExport).toBeDisabled()
      const [processFile] = await Promise.all([page.waitForEvent('download'), processExport.click()])
      expect(processFile.suggestedFilename()).toBe('Diem_qua_trinh.xlsx')
      await page.getByRole('combobox', { name: 'Bài cuối kỳ' }).selectOption('12')
      const [finalFile] = await Promise.all([page.waitForEvent('download'), finalExport.click()])
      expect(finalFile.suggestedFilename()).toBe('Diem_cuoi_ky.xlsx')
      await fit()
      await studentTab.click()
      await expect(page.getByRole('table', { name: 'Danh sách sinh viên' })).toBeVisible()
      await expect(page.getByText('1 sinh viên chưa được gán chương trình. Cần gán để tính kết quả PI/PLO của học phần này.')).toBeVisible()

      const row = page.locator('#section-student-32')
      const result = row.getByRole('link', { name: 'Xem kết quả' })
      await result.evaluate(link => link.scrollIntoView({ block: 'center', inline: 'center' }))
      const position = () => row.evaluate(element => [element.getBoundingClientRect().top, element.closest('.card-b').scrollLeft])
      await result.evaluate(link => link.addEventListener('click', () => {
        const row = link.closest('tr')
        sessionStorage.setItem('result-origin', JSON.stringify([row.getBoundingClientRect().top, row.closest('.card-b').scrollLeft]))
      }, { once: true }))
      await result.click()
      await expect(page.getByRole('heading', { name: 'Nguyễn Minh An 32' })).toBeVisible()
      await expect(page.getByRole('link', { name: 'Về danh sách sinh viên' })).toBeInViewport()
      await expect(page.getByRole('heading', { name: 'Nguyễn Minh An 32' })).toBeInViewport()
      await expect(page.getByRole('heading', { name: 'Lớp DAWH430784_01' })).toBeInViewport()
      const [top, left] = await page.evaluate(() => JSON.parse(sessionStorage.getItem('result-origin')))
      await active(/^Sinh viên/)
      await fit()
      await page.screenshot({ path: testInfo.outputPath('ket-qua-sinh-vien.png') })
      await page.getByRole('button', { name: 'Bài giữa kỳ', exact: true }).click()
      await page.getByRole('button', { name: 'SV sau →' }).click()
      await expect(page.getByRole('heading', { name: 'Nguyễn Minh An 33' })).toBeVisible()
      await page.getByRole('link', { name: 'Về danh sách sinh viên' }).click()
      await expect(row).toHaveClass(/student-returned/)
      await expect(result).toBeFocused()
      await expect.poll(async () => Math.abs((await position())[0] - top)).toBeLessThanOrEqual(2)
      await expect.poll(async () => Math.abs((await position())[1] - left)).toBeLessThanOrEqual(2)

      const profile = row.getByRole('link', { name: 'Nguyễn Minh An 32' })
      await profile.click()
      await page.goBack()
      await expect(profile).toBeFocused()
      await page.goto('/sections/1/students/40?exam=10')
      await expect(page.getByRole('heading', { name: 'Nguyễn Minh An 40' })).toBeVisible()
      await page.getByRole('link', { name: 'Về danh sách sinh viên' }).click()
      await expect(page).toHaveURL(/\?tab=students&student=40$/)
      await expect(page.locator('#section-student-40')).toHaveClass(/student-returned/)
      await expect(page.locator('#section-student-40')).toBeInViewport()
      expect(page.context().pages()).toHaveLength(1)
      expect(errors).toEqual([])
    })
  })
}
