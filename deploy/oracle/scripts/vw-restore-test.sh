#!/bin/sh
# EDGAR Vaultwarden · 還原演練（在 Contabo 以 root 執行；不碰正式服務）
#
# 解密最新離站備份 → 驗 MANIFEST 與 SQLite integrity → 用同版映像在 127.0.0.1:18222
# 起暫時容器 → /alive 必須 200 → 比對 users/ciphers 筆數 → 清掉暫時容器與檔案。
# 私鑰：AGE_KEY（root 600），只用來解密，不印出。
set -eu
umask 077

SRC=${SRC:-/srv/edgar/backups/vaultwarden/e2-01}
AGE_KEY=${AGE_KEY:-/srv/edgar/secrets/vaultwarden-backup-age.key}
IMAGE=${IMAGE:-vaultwarden/server:1.37.5}
PORT=${PORT:-18222}
NAME=vw-restore-test-$$

die() { printf 'RESTORE_TEST_FAILED %s\n' "$1" >&2; exit 1; }
[ -r "$AGE_KEY" ] || die "cannot read $AGE_KEY"
file=${1:-$(ls -1t "$SRC"/vw-*.tar.age 2>/dev/null | head -1)}
[ -n "$file" ] && [ -f "$file" ] || die "no backup file"

work=$(mktemp -d /var/tmp/vw-restore.XXXXXX)
trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT

age -d -i "$AGE_KEY" "$file" | tar -C "$work" -xf - || die "decrypt/untar failed"
( cd "$work/data" && sha256sum -c --quiet ../MANIFEST.sha256 ) || die "manifest mismatch"
[ "$(sqlite3 "$work/data/db.sqlite3" 'PRAGMA integrity_check;')" = ok ] || die "integrity_check failed"
[ -f "$work/data/rsa_key.pem" ] || die "rsa_key.pem missing"
. "$work/INFO"
u=$(sqlite3 "$work/data/db.sqlite3" 'SELECT count(*) FROM users;')
c=$(sqlite3 "$work/data/db.sqlite3" 'SELECT count(*) FROM ciphers;')
[ "$u" = "$users" ] && [ "$c" = "$ciphers" ] || die "row counts differ from INFO"

docker run -d --name "$NAME" -p 127.0.0.1:$PORT:80 \
  -e DOMAIN=http://127.0.0.1:$PORT -e SIGNUPS_ALLOWED=false -e INVITATIONS_ALLOWED=false \
  -v "$work/data:/data" "$IMAGE" >/dev/null || die "docker run failed"
code=000; i=0
while [ $i -lt 30 ]; do
  code=$(curl -s -o /dev/null -m 3 -w '%{http_code}' "http://127.0.0.1:$PORT/alive" || true)
  [ "$code" = 200 ] && break; i=$((i+1)); sleep 2
done
[ "$code" = 200 ] || die "restored instance /alive=$code"
u2=$(sqlite3 "$work/data/db.sqlite3" 'SELECT count(*) FROM users;')

printf 'RESTORE_TEST_OK file=%s stamp=%s users=%s ciphers=%s alive=%s after_start_users=%s files=%s\n' \
  "$(basename "$file")" "$stamp" "$u" "$c" "$code" "$u2" "$(wc -l < "$work/MANIFEST.sha256")"
