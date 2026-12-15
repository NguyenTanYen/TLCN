<?php
require_once(__DIR__ . '/../../config.php');
require_once(__DIR__ . '/lib.php');

$token = required_param('token', PARAM_RAW_TRIMMED);
$next = optional_param('next', '/', PARAM_LOCALURL);
$PAGE->set_url(new moodle_url('/local/clo/sso_in.php'));
$PAGE->set_context(context_system::instance());

$claims = \local_clo\sso::verify_incoming($token, \local_clo\sso::secret());

$cache = \cache::make_from_params(\cache_store::MODE_APPLICATION, 'local_clo', 'ssojti', [], ['simplekeys' => true, 'ttl' => 300]);
$key = substr(hash('sha256', $claims['jti']), 0, 40);
if ($cache->get($key)) {
    throw new \moodle_exception('ssoused', 'local_clo');
}
$cache->set($key, 1);

$user = $DB->get_record('user', ['username' => core_text::strtolower($claims['sub']), 'mnethostid' => $CFG->mnet_localhost_id,
    'deleted' => 0, 'suspended' => 0]);
if (!$user || isguestuser($user) || $user->auth === 'nologin') {
    throw new \moodle_exception('ssonouser', 'local_clo', '', s($claims['sub']));
}
if (isset($claims['idnumber']) && (is_siteadmin($user)
        || strcasecmp($user->idnumber ?? '', $claims['idnumber']) !== 0
        || strcasecmp($user->email ?? '', $claims['email'] ?? '') !== 0)) {
    throw new \moodle_exception('ssonouser', 'local_clo', '', s($claims['sub']));
}
if (is_siteadmin($user)) {
    if ($claims['role'] !== 'admin') {
        throw new \moodle_exception('ssoadmin', 'local_clo');
    }
} else if (!get_user_capability_course('local/clo:launch', $user->id, false, 'id', '', 1)
        && !has_capability('local/clo:launch', context_system::instance(), $user)) {
    throw new \moodle_exception('ssonotteacher', 'local_clo', '', s($claims['sub']));
}
if ($USER && !empty($USER->id) && (int)$USER->id !== (int)$user->id) {
    require_logout();
}
unset_user_preference('auth_forcepasswordchange', $user);
$user = get_complete_user_data('id', $user->id);
complete_user_login($user);
redirect(new moodle_url($next === '' ? '/' : $next));
