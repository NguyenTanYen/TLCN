export const MENUS = {
  department_head: [
    ['Bộ môn', [['/', 'Tổng quan bộ môn'], ['/lecturers', 'Tài khoản giảng viên']]],
  ],
  lecturer: [
    ['Bắt đầu', [['/', 'Tổng quan', [], 'Việc cần làm tiếp theo và đường tắt tới từng chức năng']]],
    ['Giảng dạy', [['/courses', 'Môn học của tôi', ['/sections', '/exams'], 'Các lớp bạn dạy: tạo bài kiểm tra, chấm điểm (kể cả bằng rubric), xem kết quả, học liệu, ôn tập cho sinh viên yếu'],
      ['/questions', 'Ngân hàng câu hỏi', [], 'Soạn, nhập từ Word/Excel và quản lý câu hỏi của môn']]],
    ['Tra cứu', [['/programs', 'Chương trình đào tạo', [], 'Xem chuẩn đầu ra, chỉ báo và các học phần của chương trình']]],
    ['Trợ giúp', [['/huong-dan', 'Hướng dẫn sử dụng', [], 'Cách làm từng việc, giải thích các thuật ngữ']]],
  ],
  admin: [
    ['Bắt đầu', [['/', 'Tổng quan', [], 'Mức hoàn thiện thiết lập và những việc còn thiếu']]],
    ['Đào tạo', [['/programs', 'Chương trình đào tạo', [], 'Khai báo chương trình, chuẩn đầu ra (PLO) và chỉ báo đo (PI)'],
      ['/courses', 'Học phần', [], 'Đề cương, chuẩn đầu ra môn học (CLO) và liên kết CLO với PI'],
      ['/departments', 'Bộ môn và phân quyền', [], 'Phân công Trưởng bộ môn và xác định học phần thuộc từng bộ môn'],
      ['/lecturers', 'Giảng viên và tài khoản', [], 'Cấp tài khoản, đặt lại mật khẩu, khóa tài khoản và đồng bộ lớp của giảng viên lên Moodle'],
      ['/import', 'Nhập từ Excel', [], 'Nhập riêng từng loại: giảng viên, môn học, phân công giảng dạy, phân công đánh giá PI, sinh viên']]],
    ['Giảng dạy', [['/sections', 'Lớp học phần', ['/exams'], 'Mở lớp, phân công giảng viên, đưa danh sách sinh viên, nối với Moodle'],
      ['/questions', 'Ngân hàng câu hỏi', [], 'Kho câu hỏi dùng chung của các môn']]],
    ['Đánh giá', [['/pi-plans', 'Kế hoạch đo chỉ báo (PI)', [], 'Chọn môn và học kỳ lấy số liệu để đo từng chỉ báo'],
      ['/plo-summary', 'Kết quả chương trình (PLO)', [], 'Tỷ lệ đạt từng chuẩn đầu ra chương trình theo năm học, xuất biểu mẫu']]],
    ['Hệ thống', [['/system', 'Kết nối Moodle', [], 'Kiểm tra và cấu hình kết nối với Moodle'],
      ['/huong-dan', 'Hướng dẫn sử dụng', [], 'Cách làm từng việc, giải thích các thuật ngữ']]],
  ],
}
