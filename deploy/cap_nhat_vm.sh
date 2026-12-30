#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[ -f .env ] || { echo "Chưa có .env trong thư mục deploy"; exit 1; }
set -a; . ./.env; set +a
C=(docker compose --env-file .env -f docker-compose.prod.yml)
if [ -f docker-compose.override.yml ]; then
  C+=(-f docker-compose.override.yml)
fi
"${C[@]}" config --quiet

echo "== Dựng ảnh app từ commit hiện tại"
"${C[@]}" build app

umask 077
SAO_LUU=$(mktemp "$HOME/sao_luu_truoc_cap_nhat_$(date +%Y%m%d_%H%M%S)_XXXXXX.sql")
echo "== Sao lưu CSDL vào $SAO_LUU"
if ! "${C[@]}" exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump -uroot --single-transaction --routines --events --all-databases' > "$SAO_LUU" || [ ! -s "$SAO_LUU" ]; then
  rm -f -- "$SAO_LUU"
  echo "Không sao lưu được CSDL, dừng trước khi cài bản mới."
  exit 1
fi

echo "== Cập nhật plugin local_clo và giao diện theme_ute trên Moodle"
tar -C ../moodle/local -cf - clo | "${C[@]}" exec -T moodle tar -C /var/www/html/local -xf -
tar -C ../moodle/theme -cf - ute | "${C[@]}" exec -T moodle tar -C /var/www/html/theme -xf -
"${C[@]}" exec -T moodle chown -R www-data:www-data /var/www/html/local/clo /var/www/html/theme/ute
"${C[@]}" exec -T moodle sh -c 'if [ -d theme/ute ] && [ ! -e theme/ute/pix/favicon.ico ] && [ -f theme/boost/pix/favicon.ico ]; then mkdir -p theme/ute/pix && cp theme/boost/pix/favicon.ico theme/ute/pix/; fi'
"${C[@]}" exec -T moodle php admin/cli/purge_caches.php
"${C[@]}" exec -T moodle php admin/cli/upgrade.php --non-interactive
"${C[@]}" exec -T moodle php -r '
  define("CLI_SCRIPT", true);
  require "config.php";
  foreach (["shortname" => ["ute", "HCM-UTE"], "fullname" => ["HCMUTE Moodle (demo)", "HCM-UTE Moodle (demo)"]] as $cot => [$cu, $moi]) {
      if ($DB->get_field("course", $cot, ["id" => SITEID]) === $cu) {
          $DB->set_field("course", $cot, $moi, ["id" => SITEID]);
          echo "Tên trang Moodle: $moi\n";
      }
  }
'
"${C[@]}" exec -T moodle php admin/cli/purge_caches.php
"${C[@]}" exec -T moodle php -r '
  define("CLI_SCRIPT", true);
  require "config.php";
  $plugin = new stdClass();
  require "local/clo/version.php";
  $installed = (int)get_config("local_clo", "version");
  if ($installed !== (int)$plugin->version) {
      fwrite(STDERR, "local_clo: phiên bản cài đặt không khớp với mã nguồn.\n");
      exit(1);
  }
  echo "local_clo đã cài: $installed\n";
'

echo "== Khởi động app và chạy migration"
"${C[@]}" up -d --no-build app

if grep -q "listen 443" nginx/active.conf 2>/dev/null; then
  sed "s/IP_CONG_KHAI/${IP_CONG_KHAI}/g" nginx/https.conf > nginx/active.conf
fi
"${C[@]}" exec -T nginx nginx -t
"${C[@]}" exec -T nginx nginx -s reload

echo "== Chờ hệ thống sẵn sàng"
for i in $(seq 1 40); do
  if "${C[@]}" exec -T app python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/public-config', timeout=5)" >/dev/null 2>&1; then
    echo "== Kiểm tra CSDL phân quyền và dịch vụ Moodle"
    "${C[@]}" exec -T app python - <<'PY'
from sqlalchemy import select, text
from app.database import engine
from app.models import Course, Lecturer
from app.services import lms

with engine.connect() as db:
    for model in (Course, Lecturer):
        db.execute(select(model).limit(0))
    if db.execute(text("SELECT 1 FROM users WHERE role='department_head' AND is_active=1 LIMIT 1")).scalar():
        raise SystemExit("Còn tài khoản Trưởng bộ môn chưa bị vô hiệu hóa.")
if not lms.configured():
    raise SystemExit("App đã khởi động, nhưng chưa cấu hình Moodle Web Service.")
try:
    available = {f["name"] for f in lms.site_info()["functions"]}
except (lms.MoodleWSError, KeyError):
    raise SystemExit("App đã khởi động, nhưng chưa xác nhận được Moodle Web Service.")
required = {"local_clo_ensure_users", "local_clo_set_user_suspended", "local_clo_provision_course", "local_clo_add_resource"}
if missing := required - available:
    raise SystemExit("Moodle Web Service chưa bật: " + ", ".join(sorted(missing)))
PY
    echo "Hệ thống đã chạy: https://app.${IP_CONG_KHAI}.sslip.io"
    exit 0
  fi
  sleep 3
done
echo "Hệ thống chưa phản hồi sau khi cập nhật."
"${C[@]}" logs --tail=100 app
exit 1
