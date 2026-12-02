<?php
define('CLI_SCRIPT', true);
require(__DIR__ . '/../../../config.php');

$results = $DB->count_records('local_clo_result');
$exams = $DB->count_records('local_clo_exam');
$DB->delete_records('local_clo_result');
$DB->delete_records('local_clo_exam');
echo "Da xoa $exams bai va $results ket qua cu cua plugin local_clo.\n";
