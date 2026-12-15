<?php
namespace local_clo\external;

defined('MOODLE_INTERNAL') || die();

use core_external\external_api;
use core_external\external_function_parameters;
use core_external\external_multiple_structure;
use core_external\external_single_structure;
use core_external\external_value;

class ensure_users extends external_api {

    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'users' => new external_multiple_structure(provision_course::person_structure(), 'Tài khoản cần có trên Moodle'),
            'newuserpassword' => new external_value(PARAM_RAW, 'Mật khẩu ban đầu cho tài khoản mới tạo', VALUE_DEFAULT, ''),
            'forcepasswordchange' => new external_value(PARAM_BOOL, 'Bắt đổi mật khẩu ở lần đăng nhập đầu', VALUE_DEFAULT, false),
            'strictidentity' => new external_value(PARAM_BOOL, 'Chỉ dùng lại tài khoản có cùng mã và email', VALUE_DEFAULT, false),
        ]);
    }

    public static function execute($users, $newuserpassword = '', $forcepasswordchange = false, $strictidentity = false): array {
        $p = self::validate_parameters(self::execute_parameters(), compact('users', 'newuserpassword', 'forcepasswordchange', 'strictidentity'));
        $sys = \context_system::instance();
        self::validate_context($sys);
        require_capability('local/clo:manage', $sys);
        require_capability('moodle/user:create', $sys);

        $created = 0;
        $map = [];
        foreach ($p['users'] as $person) {
            if ($p['strictidentity']) {
                self::check_identity($person);
            }
            $uid = provision_course::ensure_user($person, $p['newuserpassword'], $created, !empty($p['forcepasswordchange']));
            if ($uid) {
                if ($p['strictidentity']) {
                    self::check_identity($person);
                }
                $map[] = ['username' => \core_text::strtolower(trim($person['username'])), 'userid' => $uid];
            }
        }
        return ['created' => $created, 'users' => $map];
    }

    private static function check_identity(array $person): void {
        global $DB, $CFG;
        $username = \core_text::strtolower(trim($person['username']));
        $email = \core_text::strtolower(trim($person['email']));
        $code = trim($person['idnumber']);
        if (!$username || !$code || !validate_email($email)) {
            throw new \invalid_parameter_exception('Thiếu mã giảng viên hoặc email định danh Moodle');
        }
        $existing = $DB->get_record('user', ['username' => $username, 'mnethostid' => $CFG->mnet_localhost_id, 'deleted' => 0]);
        if ($existing && ($existing->suspended || is_siteadmin($existing) || $existing->auth === 'nologin'
                || strcasecmp(trim($existing->idnumber ?? ''), $code) !== 0
                || strcasecmp(trim($existing->email ?? ''), $email) !== 0)) {
            throw new \invalid_parameter_exception('Tài khoản Moodle cùng tên không khớp định danh giảng viên hoặc không sử dụng được');
        }
        if (!$existing && $DB->record_exists('user', ['email' => $email, 'deleted' => 0])) {
            throw new \invalid_parameter_exception('Email định danh đã được dùng trên Moodle');
        }
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure([
            'created' => new external_value(PARAM_INT, 'Số tài khoản Moodle mới tạo'),
            'users' => new external_multiple_structure(new external_single_structure([
                'username' => new external_value(PARAM_RAW, 'Tên đăng nhập'),
                'userid' => new external_value(PARAM_INT, 'mdl_user.id'),
            ])),
        ]);
    }
}
