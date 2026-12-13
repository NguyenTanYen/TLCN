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
        ]);
    }

    public static function execute($users, $newuserpassword = '', $forcepasswordchange = false): array {
        $p = self::validate_parameters(self::execute_parameters(), compact('users', 'newuserpassword', 'forcepasswordchange'));
        $sys = \context_system::instance();
        self::validate_context($sys);
        require_capability('local/clo:manage', $sys);
        require_capability('moodle/user:create', $sys);

        $created = 0;
        $map = [];
        foreach ($p['users'] as $person) {
            $uid = provision_course::ensure_user($person, $p['newuserpassword'], $created, !empty($p['forcepasswordchange']));
            if ($uid) {
                $map[] = ['username' => \core_text::strtolower(trim($person['username'])), 'userid' => $uid];
            }
        }
        return ['created' => $created, 'users' => $map];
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
