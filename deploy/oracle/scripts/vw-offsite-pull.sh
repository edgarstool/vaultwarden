#!/bin/sh
# EDGAR Vaultwarden · 離站副本＋健康回報（在 Contabo 以 edgar 執行）
#
# 1. 從 e2-01 拉最新加密備份到 Contabo，讀回 SHA-256 比對
# 2. 檢查備份新鮮度（< MAX_AGE_H 小時）與 https://vault.edgars.tools/alive
# 3. 結果用 Sentry cron check-in 回報（漏跑或失敗 → Sentry 寄信告警）
# 不讀、不印任何密碼；Sentry check-in URL 從 MONITOR_ENV 讀（chmod 600）。
set -eu
umask 077

SRC_HOST=${SRC_HOST:-e2-01}
SRC_DIR=${SRC_DIR:-/srv/edgar/backups/vaultwarden}
DEST=${DEST:-/srv/edgar/backups/vaultwarden/e2-01}
KEEP=${KEEP:-30}
MAX_AGE_H=${MAX_AGE_H:-26}
ALIVE_URL=${ALIVE_URL:-https://vault.edgars.tools/alive}
MONITOR_ENV=${MONITOR_ENV:-/srv/edgar/secrets/vaultwarden-monitor.env}
RESTORE_DAY=${RESTORE_DAY:-01}   # 每月這天順便跑還原演練（失敗也會告警）
RESTORE_CMD=${RESTORE_CMD:-/usr/local/sbin/edgar-vw-restore-test}
SSH="ssh -o BatchMode=yes -o ConnectTimeout=15"

CHECKIN_URL=
[ -r "$MONITOR_ENV" ] && . "$MONITOR_ENV"   # 提供 CHECKIN_URL
checkin() { [ -n "$CHECKIN_URL" ] && curl -fsS -m 10 -o /dev/null "$CHECKIN_URL?status=$1" || true; }
fail() { printf 'OFFSITE_FAILED %s\n' "$1" >&2; checkin error; exit 1; }

checkin in_progress
mkdir -p "$DEST"; chmod 700 "$DEST"

latest=$($SSH "$SRC_HOST" "sudo -n sh -c 'ls -1t $SRC_DIR/vw-*.tar.age 2>/dev/null | head -1'") || fail "ssh list failed"
[ -n "$latest" ] || fail "no backup on $SRC_HOST"
name=$(basename "$latest")
age_s=$($SSH "$SRC_HOST" "sudo -n sh -c 'echo \$((\$(date +%s) - \$(stat -c %Y $latest)))'") || fail "stat failed"
[ "$age_s" -lt $((MAX_AGE_H * 3600)) ] || fail "latest backup $name is ${age_s}s old"

if [ ! -f "$DEST/$name" ]; then
  rsync -a --timeout=120 -e "$SSH" --rsync-path="sudo -n rsync" "$SRC_HOST:$latest" "$SRC_HOST:$latest.sha256" "$DEST/" || fail "rsync failed"
fi
( cd "$DEST" && sha256sum -c --status "$name.sha256" ) || fail "sha256 mismatch for $name"
head -c 21 "$DEST/$name" | grep -q '^age-encryption.org/' || fail "bad age header"

ls -1t "$DEST"/vw-*.tar.age 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r f; do rm -f "$f" "$f.sha256"; done

code=$(curl -s -o /dev/null -m 15 -w '%{http_code}' "$ALIVE_URL" || true)
[ "$code" = 200 ] || fail "alive returned $code"

restore=skipped
if [ "$(date +%d)" = "$RESTORE_DAY" ] || [ "${FORCE_RESTORE_TEST:-0}" = 1 ]; then
  out=$(sudo -n "$RESTORE_CMD" "$DEST/$name" 2>&1 | tail -1) || fail "monthly restore test failed: $out"
  case $out in RESTORE_TEST_OK*) restore=ok ;; *) fail "monthly restore test: $out" ;; esac
  printf '%s\n' "$out"
fi

checkin ok
printf 'OFFSITE_OK %s age=%ss alive=%s restore_test=%s\n' "$name" "$age_s" "$code" "$restore"
