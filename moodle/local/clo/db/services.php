<?php
defined('MOODLE_INTERNAL') || die();

$functions = [
    'local_clo_delete_exam_activity' => [
        'classname'   => 'local_clo\external\delete_exam_activity',
        'description' => 'Xóa hoạt động Quiz hoặc Offline Quiz được liên kết và chưa có bài làm.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:manageactivities',
    ],
    'local_clo_create_quiz' => [
        'classname'   => 'local_clo\external\create_quiz',
        'description' => 'Tạo Quiz (xáo trộn phương án) trong khóa học từ tệp Moodle XML do hệ thống phân tích CĐR sinh ra.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:manageactivities, moodle/question:add',
    ],
    'local_clo_create_offlinequiz' => [
        'classname'   => 'local_clo\external\create_offlinequiz',
        'description' => 'Tạo bài thi giấy (Offline Quiz nhiều nhóm đề) từ tệp Moodle XML và sinh tệp đề, phiếu trả lời, đáp án để in.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:manageactivities, moodle/question:add',
    ],
    'local_clo_get_offlinequiz' => [
        'classname'   => 'local_clo\external\get_offlinequiz',
        'description' => 'Trạng thái bài thi giấy: tệp đề/phiếu của từng nhóm và số bài Moodle đã chấm.',
        'type'        => 'read',
        'capabilities' => 'local/clo:manage',
    ],
    'local_clo_process_scans' => [
        'classname'   => 'local_clo\external\process_scans',
        'description' => 'Cho Offline Quiz nhận diện và chấm ngay các phiếu trả lời đã quét đang chờ trong hàng đợi.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage',
    ],
    'local_clo_sync_questions' => [
        'classname'   => 'local_clo\external\sync_questions',
        'description' => 'Đồng bộ ngân hàng câu hỏi hai chiều: tạo mới / tạo phiên bản mới câu hỏi QB-n trong khóa học, gắn idnumber cho câu soạn trên Moodle.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/question:add',
    ],
    'local_clo_restrict_users' => [
        'classname'   => 'local_clo\external\restrict_users',
        'description' => 'Bài phụ đạo: chỉ cho các SV được giao làm Quiz (nhóm + điều kiện truy cập "thuộc nhóm").',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:managegroups',
    ],
    'local_clo_push_results' => [
        'classname'   => 'local_clo\external\push_results',
        'description' => 'Nhận kết quả phân tích CĐR (điểm, mức đạt CLO, lộ trình ôn tập) và trạng thái công bố của một bài kiểm tra.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage',
    ],
    'local_clo_provision_course' => [
        'classname'   => 'local_clo\external\provision_course',
        'description' => 'Tạo khóa học cho lớp học phần (nếu chưa có) và ghi danh giảng viên, sinh viên; tạo tài khoản Moodle còn thiếu.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:create, moodle/user:create, enrol/manual:enrol',
    ],
    'local_clo_set_user_suspended' => [
        'classname'   => 'local_clo\external\set_user_suspended',
        'description' => 'Khóa hoặc mở khóa tài khoản Moodle theo tên đăng nhập (đồng bộ với trạng thái tài khoản giảng viên trên hệ thống).',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/user:update',
    ],
    'local_clo_ensure_users' => [
        'classname'   => 'local_clo\external\ensure_users',
        'description' => 'Tạo tài khoản Moodle cho giảng viên nếu chưa có (theo tên đăng nhập), dùng lại tài khoản đã có.',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/user:create',
    ],
    'local_clo_delete_course' => [
        'classname'   => 'local_clo\external\delete_course',
        'description' => 'Xóa khóa học Moodle của lớp học phần khi lớp bị xóa trên hệ thống (chỉ xóa khi mã khóa học trùng mã lớp).',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:delete',
    ],
    'local_clo_add_resource' => [
        'classname'   => 'local_clo\external\add_resource',
        'description' => 'Đẩy học liệu (PDF, PPTX, DOCX…) từ hệ thống phân tích lên khóa học thành hoạt động Tệp (mod_resource).',
        'type'        => 'write',
        'capabilities' => 'local/clo:manage, moodle/course:manageactivities',
    ],
];

$services = [
    'Hệ thống phân tích CĐR' => [
        'functions' => ['local_clo_create_quiz', 'local_clo_create_offlinequiz', 'local_clo_get_offlinequiz', 'local_clo_process_scans', 'local_clo_delete_exam_activity',
                        'local_clo_sync_questions', 'local_clo_restrict_users', 'local_clo_push_results', 'local_clo_add_resource', 'local_clo_provision_course', 'local_clo_set_user_suspended', 'local_clo_ensure_users', 'local_clo_delete_course',
                        'core_webservice_get_site_info', 'core_course_get_contents'],
        'shortname' => 'local_clo',
        'restrictedusers' => 0,
        'enabled' => 1,
        'downloadfiles' => 1,
        'uploadfiles' => 0,
    ],
];
