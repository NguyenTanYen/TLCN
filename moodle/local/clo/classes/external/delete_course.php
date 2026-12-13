<?php
namespace local_clo\external;

defined('MOODLE_INTERNAL') || die();

use core_external\external_api;
use core_external\external_function_parameters;
use core_external\external_single_structure;
use core_external\external_value;

class delete_course extends external_api {

    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'courseid' => new external_value(PARAM_INT, 'mdl_course.id'),
            'idnumber' => new external_value(PARAM_RAW, 'Mã khóa học phải trùng (mã lớp học phần) thì mới xóa'),
        ]);
    }

    public static function execute($courseid, $idnumber): array {
        global $CFG, $DB;
        require_once($CFG->dirroot . '/course/lib.php');
        $p = self::validate_parameters(self::execute_parameters(), compact('courseid', 'idnumber'));
        $sys = \context_system::instance();
        self::validate_context($sys);
        require_capability('local/clo:manage', $sys);
        require_capability('moodle/course:delete', $sys);

        $course = $DB->get_record('course', ['id' => $p['courseid']]);
        if (!$course) {
            return ['deleted' => false, 'reason' => 'missing'];
        }
        if ((int)$course->id === (int)SITEID || trim($p['idnumber']) === '' ||
                \core_text::strtolower($course->idnumber) !== \core_text::strtolower(trim($p['idnumber']))) {
            return ['deleted' => false, 'reason' => 'idnumber'];
        }
        delete_course($course, false);
        fix_course_sortorder();
        return ['deleted' => true, 'reason' => ''];
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure([
            'deleted' => new external_value(PARAM_BOOL, 'Đã xóa khóa học'),
            'reason' => new external_value(PARAM_ALPHA, 'missing = không còn trên Moodle; idnumber = mã không khớp nên giữ nguyên', VALUE_DEFAULT, ''),
        ]);
    }
}
