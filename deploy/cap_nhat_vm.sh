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

echo "== Cập nhật plugin local_clo trên Moodle"
tar -C ../moodle/local -cf - clo | "${C[@]}" exec -T moodle tar -C /var/www/html/local -xf -
"${C[@]}" exec -T moodle chown -R www-data:www-data /var/www/html/local/clo
"${C[@]}" exec -T moodle php admin/cli/upgrade.php --non-interactive
"${C[@]}" exec -T moodle php admin/cli/purge_caches.php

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
    echo "Hệ thống đã chạy: https://app.${IP_CONG_KHAI}.sslip.io"
    exit 0
  fi
  sleep 3
done
echo "Hệ thống chưa phản hồi sau khi cập nhật."
"${C[@]}" logs --tail=100 app
exit 1
