#!/bin/sh
# Pre-change backup for the Vaultwarden deploy on e2-01. Records the running
# image, compose file and a consistent SQLite copy of /data. Does not stop the
# container, does not print .env.
#
# Optional: D (deploy dir; default /srv/edgar/vaultwarden)
# Optional: B (backup dir; default /srv/edgar/backups/vaultwarden-predeploy-<timestamp>)
#
#   sudo sh deploy/oracle/BACKUP.sh
set -eu
die() { printf '%s\n' "$1" >&2; exit 1; }
D=${D:-/srv/edgar/vaultwarden}
B=${B:-/srv/edgar/backups/vaultwarden-predeploy-$(date +%Y%m%d-%H%M%S)}
case $D$B in *[!A-Za-z0-9_./-]*) die "abort: D/B contain unsupported characters" ;; esac
[ ! -e "$B" ] || die "abort: backup directory already exists"
umask 077
mkdir -p "$B"; chmod 700 "$B"
if [ -f "$D/docker-compose.yml" ]; then cp -p "$D/docker-compose.yml" "$B/"; fi
if [ -f "$D/.env" ]; then cp -p "$D/.env" "$B/.env"; fi   # copied, never printed
docker inspect --format '{{.Config.Image}} {{.Image}}' edgar-vaultwarden > "$B/image.txt" 2>/dev/null || echo none > "$B/image.txt"
if [ -f "$D/data/db.sqlite3" ]; then
  mkdir "$B/data"
  sqlite3 "$D/data/db.sqlite3" ".backup '$B/data/db.sqlite3'"
  [ "$(sqlite3 "$B/data/db.sqlite3" 'PRAGMA integrity_check;')" = ok ] || die "abort: db copy failed integrity_check"
  tar -C "$D/data" --exclude=./db.sqlite3 --exclude=./db.sqlite3-wal --exclude=./db.sqlite3-shm --exclude=./icon_cache -cf - . | tar -C "$B/data" -xf -
  data_note=saved
else
  data_note=none
fi
printf 'backup: %s\nimage: %s\ndata: %s\n' "$B" "$(cat "$B/image.txt")" "$data_note"
