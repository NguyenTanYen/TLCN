<?php
namespace local_clo\external;

defined('MOODLE_INTERNAL') || die();

use core_external\external_api;
use core_external\external_function_parameters;
use core_external\external_single_structure;
use core_external\external_value;

class create_quiz extends external_api {

    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'courseid' => new external_value(PARAM_INT, 'Khóa học Moodle'),
            'examref' => new external_value(PARAM_INT, 'Mã bài kiểm tra bên hệ thống phân tích (exams.id)'),
            'name' => new external_value(PARAM_TEXT, 'Tên Quiz'),
            'questionsxml' => new external_value(PARAM_RAW, 'Nội dung tệp Moodle XML'),
            'grade' => new external_value(PARAM_FLOAT, 'Thang điểm', VALUE_DEFAULT, 10),
            'timeopen' => new external_value(PARAM_INT, 'Thời điểm mở (unix)', VALUE_DEFAULT, 0),
            'timeclose' => new external_value(PARAM_INT, 'Thời điểm đóng (unix)', VALUE_DEFAULT, 0),
            'timelimit' => new external_value(PARAM_INT, 'Thời gian làm bài (giây)', VALUE_DEFAULT, 0),
            'reviewmode' => new external_value(PARAM_ALPHA, 'SV được xem lại: full | result | score', VALUE_DEFAULT, 'full'),
            'shufflequestions' => new external_value(PARAM_BOOL, 'Xáo thứ tự câu hỏi', VALUE_DEFAULT, false),
            'shuffleanswers' => new external_value(PARAM_BOOL, 'Xáo thứ tự phương án trong mỗi câu', VALUE_DEFAULT, true),
            'makeupusers' => new external_value(PARAM_SEQUENCE, 'Danh sách người học thi bù', VALUE_DEFAULT, ''),
        ]);
    }

    public static function execute($courseid, $examref, $name, $questionsxml, $grade = 10, $timeopen = 0, $timeclose = 0,
            $timelimit = 0, $reviewmode = 'full', $shufflequestions = false, $shuffleanswers = true, $makeupusers = ''): array {
        global $CFG, $DB;
        require_once($CFG->dirroot . '/course/modlib.php');
        require_once($CFG->dirroot . '/mod/quiz/locallib.php');
        require_once($CFG->dirroot . '/local/clo/lib.php');

        $p = self::validate_parameters(self::execute_parameters(), compact('courseid', 'examref', 'name', 'questionsxml',
            'grade', 'timeopen', 'timeclose', 'timelimit', 'reviewmode', 'shufflequestions', 'shuffleanswers', 'makeupusers'));
        $course = get_course($p['courseid']);
        $context = \context_course::instance($course->id);
        self::validate_context($context);
        require_capability('local/clo:manage', $context);
        require_capability('moodle/course:manageactivities', $context);
        require_capability('moodle/question:add', $context);

        $exam = $DB->get_record('local_clo_exam', ['examref' => $p['examref']]);
        if ($exam && $exam->quizid && ($cm = get_coursemodule_from_instance('quiz', $exam->quizid, 0, false, IGNORE_MISSING))) {
            return ['quizid' => (int)$exam->quizid, 'cmid' => (int)$cm->id, 'courseid' => (int)$cm->course,
                'questions' => (int)$DB->count_records('quiz_slots', ['quizid' => $exam->quizid]), 'created' => false];
        }

        $tx = $DB->start_delegated_transaction();
        $questionids = \local_clo\question_importer::import($course, $p['questionsxml']);

        $quiz = (object)[
            'modulename' => 'quiz', 'course' => $course->id, 'section' => 0, 'visible' => 1,
            'name' => $p['name'], 'introeditor' => ['text' => '', 'format' => FORMAT_HTML, 'itemid' => 0],
            'timeopen' => $p['timeopen'], 'timeclose' => $p['timeclose'], 'timelimit' => $p['timelimit'],
            'overduehandling' => 'autosubmit', 'graceperiod' => 0,
            'preferredbehaviour' => 'deferredfeedback', 'canredoquestions' => 0,
            'attempts' => 1, 'attemptonlast' => 0, 'grademethod' => QUIZ_GRADEHIGHEST,
            'decimalpoints' => 2, 'questiondecimalpoints' => -1, 'questionsperpage' => 1,
            'navmethod' => QUIZ_NAVMETHOD_FREE, 'shuffleanswers' => (int)$p['shuffleanswers'],
            'sumgrades' => 0, 'grade' => $p['grade'], 'quizpassword' => '', 'subnet' => '', 'browsersecurity' => '-',
            'delay1' => 0, 'delay2' => 0, 'showuserpicture' => 0, 'showblocks' => 0,
        ];
        foreach (['during', 'immediately', 'open', 'closed'] as $when) {
            foreach (['attempt', 'correctness', 'maxmarks', 'marks', 'specificfeedback', 'generalfeedback',
                    'rightanswer', 'overallfeedback'] as $what) {
                $quiz->{$what . $when} = ($when === 'during') ? (int)in_array($what, ['attempt', 'maxmarks']) :
                    (int)($when === 'closed' || in_array($what, ['attempt', 'maxmarks', 'marks', 'overallfeedback']));
            }
        }
        $modinfo = create_module($quiz);
        $quizrec = $DB->get_record('quiz', ['id' => $modinfo->instance], '*', MUST_EXIST);
        local_clo_apply_review_mode((int)$quizrec->id, $p['reviewmode']);
        $marks = \local_clo\question_importer::marks($p['questionsxml']);
        foreach ($questionids as $i => $qid) {
            quiz_add_quiz_question($qid, $quizrec, 0, $marks[$i] ?? $DB->get_field('question', 'defaultmark', ['id' => $qid]));
        }
        $quizsettings = \mod_quiz\quiz_settings::create($quizrec->id);
        if ($p['shufflequestions']) {
            $sectionid = $DB->get_field('quiz_sections', 'id', ['quizid' => $quizrec->id, 'firstslot' => 1], MUST_EXIST);
            \mod_quiz\structure::create_for_quiz($quizsettings)->set_section_shuffle($sectionid, true);
        }
        \mod_quiz\grade_calculator::create($quizsettings)->recompute_quiz_sumgrades();

        $now = time();
        if ($exam) {
            $exam->courseid = $course->id; $exam->quizid = $quizrec->id; $exam->title = $p['name']; $exam->timemodified = $now;
            $DB->update_record('local_clo_exam', $exam);
        } else {
            $DB->insert_record('local_clo_exam', (object)['examref' => $p['examref'], 'courseid' => $course->id,
                'quizid' => $quizrec->id, 'title' => $p['name'], 'published' => 0, 'timecreated' => $now, 'timemodified' => $now]);
        }
        if ($p['makeupusers'] !== '') {
            if (empty($CFG->enableavailability) || !in_array('group', \core\plugininfo\availability::get_enabled_plugins())) {
                throw new \moodle_exception('invalidparameter', 'error', '', null, 'Cần bật điều kiện truy cập theo nhóm.');
            }
            $ids = array_unique(array_map('intval', explode(',', $p['makeupusers'])));
            $restriction = restrict_users::execute($course->id, $modinfo->coursemodule, $quizrec->id,
                'Thi bù #' . $p['examref'], array_values($ids));
            if ($restriction['skipped'] || !$restriction['added']) {
                throw new \moodle_exception('invalidparameter', 'error', '', null, 'Kiểm tra ghi danh nhóm thi bù.');
            }
        }
        $tx->allow_commit();
        return ['quizid' => (int)$quizrec->id, 'cmid' => (int)$modinfo->coursemodule, 'courseid' => (int)$course->id,
            'questions' => count($questionids), 'created' => true];
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure([
            'quizid' => new external_value(PARAM_INT, 'mdl_quiz.id'),
            'cmid' => new external_value(PARAM_INT, 'course module id'),
            'courseid' => new external_value(PARAM_INT, 'khóa học'),
            'questions' => new external_value(PARAM_INT, 'số câu hỏi trong Quiz'),
            'created' => new external_value(PARAM_BOOL, 'true nếu vừa tạo mới'),
        ]);
    }
}
