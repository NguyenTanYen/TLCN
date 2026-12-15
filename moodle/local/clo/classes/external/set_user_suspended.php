<?php
namespace local_clo\external;

defined('MOODLE_INTERNAL') || die();

use core_external\external_api;
use core_external\external_function_parameters;
use core_external\external_single_structure;
use core_external\external_value;

class set_user_suspended extends external_api {

    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'username' => new external_value(PARAM_RAW, 'Tên đăng nhập Moodle'),
            'suspended' => new external_value(PARAM_BOOL, '1 = khóa tài khoản, 0 = mở khóa'),
            'idnumber' => new external_value(PARAM_RAW, 'Mã giảng viên cần trùng khớp', VALUE_DEFAULT, ''),
            'email' => new external_value(PARAM_RAW, 'Email cần trùng khớp', VALUE_DEFAULT, ''),
        ]);
    }

    public static function execute($username, $suspended, $idnumber = '', $email = ''): array {
        global $CFG, $DB;
        require_once($CFG->dirroot . '/user/lib.php');
        $p = self::validate_parameters(self::execute_parameters(), compact('username', 'suspended', 'idnumber', 'email'));
        $sys = \context_system::instance();
        self::validate_context($sys);
        require_capability('local/clo:manage', $sys);
        require_capability('moodle/user:update', $sys);

        $name = \core_text::strtolower(trim($p['username']));
        $u = $name === '' ? false : $DB->get_record('user', ['username' => $name, 'mnethostid' => $CFG->mnet_localhost_id, 'deleted' => 0]);
        if (!$u) {
            return ['found' => false, 'userid' => 0, 'suspended' => false];
        }
        if (is_siteadmin($u->id) || $u->username === 'guest') {
            throw new \moodle_exception('nopermissions', 'error', '', 'suspend site administrator');
        }
        if ($p['idnumber'] !== '' && (strcasecmp(trim($u->idnumber ?? ''), $p['idnumber']) !== 0
                || strcasecmp(trim($u->email ?? ''), $p['email']) !== 0)) {
            throw new \invalid_parameter_exception('Tài khoản Moodle không khớp định danh giảng viên');
        }
        $flag = !empty($p['suspended']) ? 1 : 0;
        if ((int)$u->suspended !== $flag) {
            user_update_user((object)['id' => $u->id, 'suspended' => $flag], false, true);
        }
        if ($flag) {
            \core\session\manager::kill_user_sessions($u->id);
        }
        return ['found' => true, 'userid' => (int)$u->id, 'suspended' => (bool)$flag];
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure([
            'found' => new external_value(PARAM_BOOL, 'Có tài khoản Moodle với tên đăng nhập này'),
            'userid' => new external_value(PARAM_INT, 'mdl_user.id'),
            'suspended' => new external_value(PARAM_BOOL, 'Trạng thái khóa sau khi cập nhật'),
        ]);
    }
}
