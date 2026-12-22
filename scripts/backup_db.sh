#!/usr/bin/env bash
# Back up the production database to a compressed file in /backups.
#
#   scripts/backup_db.sh
#
# DATABASE_URL comes from the environment, or else from .env in the repo root.
# Optional: ENV_FILE (file to read instead of .env), BACKUP_DIR (default /backups),
# PGSSLMODE (default require).
#
# Restore with a pg_restore at least as new as the pg_dump that made the file:
#   pg_restore --no-owner --no-privileges -d <target database> <file>.dump
set -euo pipefail
umask 077 # backups contain personal data: readable by their owner only

die() { echo "backup_db: $*" >&2; exit 1; }

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
env_file="${ENV_FILE:-$repo_dir/.env}"
backup_dir="${BACKUP_DIR:-/backups}"

command -v pg_dump >/dev/null || die "pg_dump not found (install postgresql-client)"

url="${DATABASE_URL:-}"
if [[ -z $url && -f $env_file ]]; then
    # Read only this one line; the file is not sourced, so nothing in it runs.
    url="$(sed -nE 's/^(export[[:space:]]+)?DATABASE_URL=//p' "$env_file" | tail -n 1 | tr -d '\r')"
    url="${url%\"}"; url="${url#\"}"
    url="${url%\'}"; url="${url#\'}"
fi
[[ -n $url ]] || die "DATABASE_URL is not set and not found in $env_file"

# Split the URL into PG* variables so the password never shows up in `ps`.
exports="$(DB_URL="$url" python3 - <<'PY'
import os, shlex, sys
from urllib.parse import parse_qs, unquote, urlsplit

u = urlsplit(os.environ["DB_URL"])
if u.scheme not in ("postgres", "postgresql", "postgis") or not u.path.strip("/"):
    sys.exit("backup_db: DATABASE_URL must look like postgres://user:password@host:port/dbname")
values = {
    "PGHOST": u.hostname,
    "PGPORT": u.port,
    "PGUSER": unquote(u.username or ""),
    "PGPASSWORD": unquote(u.password or ""),
    "PGDATABASE": unquote(u.path.lstrip("/")),
    "PGSSLMODE": parse_qs(u.query).get("sslmode", [os.environ.get("PGSSLMODE", "require")])[0],
}
for key, value in values.items():
    if value:
        print(f"export {key}={shlex.quote(str(value))}")
PY
)"
eval "$exports"

[[ -d $backup_dir ]] || mkdir -p "$backup_dir" 2>/dev/null || true
[[ -d $backup_dir && -w $backup_dir ]] || die "cannot write to $backup_dir. Create it once with:
  sudo install -d -m 700 -o $(id -un) $backup_dir"

out="$backup_dir/${PGDATABASE}_$(date -u +%Y%m%dT%H%M%SZ).dump"
partial="$out.partial"
trap 'rm -f "$partial"' EXIT

echo "Backing up $PGDATABASE on ${PGHOST:-local socket} ..."
# Custom format is compressed and lets pg_restore pick individual tables.
pg_dump --format=custom --compress=9 --no-password --file="$partial"
pg_restore --list "$partial" >/dev/null || die "the dump is unreadable"
mv "$partial" "$out"

echo "Saved $out ($(du -h "$out" | cut -f1))"
