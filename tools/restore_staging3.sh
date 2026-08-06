#!/usr/bin/env bash
# Restore the dev team's staging3 dump as the local beast_staging3 mirror.
#
# Usage (Git Bash):  tools/restore_staging3.sh /path/to/staging3.dump
#
# Expects a custom-format dump (pg_dump -Fc). If the dev team also sends
# the filestore, unzip it into filestore-staging3\filestore\beast_staging3\
# (attachments 404 without it — data still restores fine).
set -euo pipefail

DUMP="${1:?usage: restore_staging3.sh <dump-file>}"
PG="/c/Program Files/PostgreSQL/17/bin"
export PGPASSWORD=odoo14
DB=beast_staging3

echo "== dropping + recreating $DB"
"$PG/psql.exe" -h localhost -U odoo14 -d postgres -c \
  "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='$DB' AND pid <> pg_backend_pid();" >/dev/null || true
"$PG/dropdb.exe"   -h localhost -U odoo14 --if-exists "$DB"
"$PG/createdb.exe" -h localhost -U odoo14 "$DB"

echo "== restoring $DUMP"
"$PG/pg_restore.exe" -h localhost -U odoo14 -d "$DB" --no-owner --no-acl "$DUMP"

echo "== neutralizing the copy (no mail leaves this machine, no external calls)"
"$PG/psql.exe" -h localhost -U odoo14 -d "$DB" <<'SQL'
UPDATE ir_mail_server SET active = false;
UPDATE fetchmail_server SET active = false;
UPDATE ir_cron SET active = false
 WHERE cron_name ILIKE '%mail%' OR cron_name ILIKE '%notify%';
UPDATE ir_config_parameter SET value = 'http://localhost:8072'
 WHERE key = 'web.base.url';
SQL

echo "== done. Start the mirror with:"
echo '   venv/Scripts/python.exe odoo/odoo-bin -c odoo.staging3.conf -d beast_staging3'
echo "   then open http://localhost:8072"
