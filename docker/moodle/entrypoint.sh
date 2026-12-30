#!/bin/bash
set -e
cd /var/www/html
until php -r 'exit(@mysqli_connect(getenv("MOODLE_DB_HOST"), getenv("MOODLE_DB_USER"), getenv("MOODLE_DB_PASS"), "moodle") ? 0 : 1);'; do
  echo "Chờ MySQL…"; sleep 3
done
if [ ! -f config.php ]; then
  su -s /bin/bash www-data -c "php admin/cli/install.php --non-interactive --agree-license --lang=en \
    --wwwroot='$MOODLE_URL' --dataroot=/var/www/moodledata --dbtype=mysqli --dbhost='$MOODLE_DB_HOST' \
    --dbname=moodle --dbuser='$MOODLE_DB_USER' --dbpass='$MOODLE_DB_PASS' --prefix=mdl_ \
    --fullname='HCM-UTE Moodle (demo)' --shortname=HCM-UTE --adminuser=admin --adminpass='$MOODLE_ADMIN_PASS' \
    --adminemail=admin@example.com" || { echo "Cài Moodle thất bại"; exit 1; }
fi
if [ -f config.php ] && echo "$MOODLE_URL" | grep -q '^https' && ! grep -q sslproxy config.php; then
  sed -i "s#require_once(__DIR__ . '/lib/setup.php');#\$CFG->sslproxy = true;\nrequire_once(__DIR__ . '/lib/setup.php');#" config.php
fi
exec "$@"
