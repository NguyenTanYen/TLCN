<?php
namespace local_clo\external;

defined('MOODLE_INTERNAL') || die();

use core_external\external_api;
use core_external\external_function_parameters;
use core_external\external_single_structure;
use core_external\external_value;

class delete_exam_activity extends external_api {

    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'examref' => new external_value(PARAM_INT, 'Mã bài kiểm tra trên hệ thống'),
            'courseid' => new external_value(PARAM_INT, 'Mã khóa học Moodle'),
            'quizid' => new external_value(PARAM_INT, 'Mã Quiz hoặc 0'),
            'offlinequizid' => new external_value(PARAM_INT, 'Mã Offline Quiz hoặc 0'),
            'confirmed' => new external_value(PARAM_BOOL, 'Xác nhận xóa cả kết quả', VALUE_DEFAULT, false),
        ]);
    }

    public static function execute($examref, $courseid, $quizid, $offlinequizid, $confirmed = false): array {
        global $CFG, $DB;
        require_once($CFG->dirroot . '/course/lib.php');
        $p = self::validate_parameters(self::execute_parameters(), compact('examref', 'courseid', 'quizid', 'offlinequizid', 'confirmed'));
        if ($p['examref'] <= 0 || $p['quizid'] < 0 || $p['offlinequizid'] < 0 ||
                ($p['quizid'] && $p['offlinequizid']) || (!$p['confirmed'] && !$p['quizid'] && !$p['offlinequizid'])) {
            throw new \invalid_parameter_exception('Cần đúng một mã hoạt động Moodle');
        }
        $context = \context_course::instance($p['courseid'], IGNORE_MISSING);
        self::validate_context($context ?: \context_system::instance());
        require_capability('local/clo:manage', $context ?: \context_system::instance());
        if (!$p['quizid'] && !$p['offlinequizid']) {
            $exam = $DB->get_record('local_clo_exam', ['examref' => $p['examref']]);
            if (!$exam) {
                return ['status' => 'missing'];
            }
            if ((int)$exam->courseid !== $p['courseid'] || $exam->quizid || $exam->offlinequizid) {
                return ['status' => 'mismatch'];
            }
            $transaction = $DB->start_delegated_transaction();
            $DB->delete_records('local_clo_result', ['cloexamid' => $exam->id]);
            $DB->delete_records('local_clo_exam', ['id' => $exam->id]);
            $transaction->allow_commit();
            return ['status' => 'deleted'];
        }
        $kind = $p['quizid'] ? 'quiz' : 'offlinequiz';
        $field = $kind . 'id';
        $instanceid = $p[$field];
        $installed = $DB->get_manager()->table_exists($kind);
        $cm = $installed ? get_coursemodule_from_instance($kind, $instanceid, 0, false, IGNORE_MISSING) : false;
        $exam = $DB->get_record('local_clo_exam', ['examref' => $p['examref']]);
        if (($cm && (int)$cm->course !== $p['courseid']) ||
                ($exam && ((int)$exam->courseid !== $p['courseid'] || (int)$exam->$field !== $instanceid)) ||
                $DB->record_exists_select('local_clo_exam', "$field = ? AND examref <> ?", [$instanceid, $p['examref']])) {
            return ['status' => 'mismatch'];
        }
        if ($cm) {
            $modulecontext = \context_module::instance($cm->id);
            // Moodle rejects module context validation for queued deletions.
            // Keep course validation, module permissions and all work checks.
            if (empty($cm->deletioninprogress)) {
                self::validate_context($modulecontext);
            }
            require_capability('moodle/course:manageactivities', $modulecontext);
        }
        if (!$p['confirmed'] && (($exam && $DB->record_exists('local_clo_result', ['cloexamid' => $exam->id])) ||
                ($cm && self::has_work($kind, $instanceid)))) {
            return ['status' => 'haswork'];
        }
        if (!$cm && $installed && $DB->record_exists($kind, ['id' => $instanceid])) {
            return ['status' => 'mismatch'];
        }
        $transaction = $DB->start_delegated_transaction();
        if ($cm) {
            course_delete_module($cm->id, false);
        }
        if ($exam) {
            $DB->delete_records('local_clo_result', ['cloexamid' => $exam->id]);
            $DB->delete_records('local_clo_exam', ['id' => $exam->id]);
        }
        $transaction->allow_commit();
        return ['status' => $cm ? 'deleted' : 'missing'];
    }

    private static function has_work(string $kind, int $instanceid): bool {
        global $DB;
        if ($kind === 'quiz') {
            return $DB->record_exists('quiz_attempts', ['quiz' => $instanceid, 'preview' => 0]);
        }
        $activity = ['offlinequizid' => $instanceid];
        return $DB->record_exists('offlinequiz_results', $activity) ||
            $DB->record_exists('offlinequiz_scanned_pages', $activity) ||
            $DB->record_exists('offlinequiz_queue', $activity);
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure([
            'status' => new external_value(PARAM_ALPHA, 'Trạng thái xử lý xóa hoạt động'),
        ]);
    }
}
