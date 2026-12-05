#!/bin/sh
# EDGAR Vaultwarden · 每晚備份 /data（在 e2-01 以 root 執行）
#
# 內容：SQLite 一致性快照（sqlite3 .backup，線上不停機）＋ /data 其餘檔案
#       （attachments/、sends/、rsa_key*、config.json…），排除 icon_cache 與 live db 檔。
# 加密：age，收件人清單 RECIPIENTS（兩把公鑰：既有備份公鑰＋VW 還原專用公鑰），
#       明文 tar 永遠不落地。
# 輸出：$OUT/vw-<stamp>.tar.age 與同名 .sha256，保留 KEEP 份。
# 離站：Contabo 的 edgar-vw-offsite.timer 會拉走並驗 SHA-256（scripts/vw-offsite-pull.sh）。
set -eu
umask 077

DATA=${DATA:-/srv/edgar/vaultwarden/data}
OUT=${OUT:-/srv/edgar/backups/vaultwarden}
RECIPIENTS=${RECIPIENTS:-/etc/edgar-vw-backup/recipients.txt}
KEEP=${KEEP:-14}

die() { printf 'BACKUP_FAILED %s\n' "$1" >&2; exit 1; }
for c in sqlite3 age tar sha256sum; do command -v "$c" >/dev/null 2>&1 || die "missing command $c"; done
[ -f "$DATA/db.sqlite3" ] || die "no db at $DATA/db.sqlite3"
[ -s "$RECIPIENTS" ] || die "no recipients file $RECIPIENTS"

STAMP=$(date +%Y%m%dT%H%M%S)
mkdir -p "$OUT"; chmod 700 "$OUT"
work=$(mktemp -d /var/tmp/vw-backup.XXXXXX)
trap 'rm -rf "$work"; rm -f "$OUT/.vw-$STAMP.tmp"' EXIT
mkdir "$work/data"

sqlite3 "$DATA/db.sqlite3" ".backup '$work/data/db.sqlite3'"
[ "$(sqlite3 "$work/data/db.sqlite3" 'PRAGMA integrity_check;')" = ok ] || die "snapshot integrity_check failed"
users=$(sqlite3 "$work/data/db.sqlite3" 'SELECT count(*) FROM users;')
ciphers=$(sqlite3 "$work/data/db.sqlite3" 'SELECT count(*) FROM ciphers;')

tar -C "$DATA" \
  --exclude=./db.sqlite3 --exclude=./db.sqlite3-wal --exclude=./db.sqlite3-shm \
  --exclude=./icon_cache --exclude=./tmp \
  -cf - . | tar -C "$work/data" -xf -
[ -f "$work/data/rsa_key.pem" ] || die "rsa_key.pem missing from /data"

( cd "$work/data" && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > "$work/MANIFEST.sha256"
printf 'stamp=%s\nusers=%s\nciphers=%s\nhost=%s\n' "$STAMP" "$users" "$ciphers" "$(hostname)" > "$work/INFO"

tar -C "$work" -cf - data MANIFEST.sha256 INFO | age -R "$RECIPIENTS" -o "$OUT/.vw-$STAMP.tmp"
head -c 21 "$OUT/.vw-$STAMP.tmp" | grep -q '^age-encryption.org/' || die "age header check failed"
mv "$OUT/.vw-$STAMP.tmp" "$OUT/vw-$STAMP.tar.age"
( cd "$OUT" && sha256sum "vw-$STAMP.tar.age" > "vw-$STAMP.tar.age.sha256" )

ls -1t "$OUT"/vw-*.tar.age 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r f; do rm -f "$f" "$f.sha256"; done

printf 'BACKUP_OK vw-%s.tar.age size=%s users=%s ciphers=%s\n' "$STAMP" "$(stat -c %s "$OUT/vw-$STAMP.tar.age")" "$users" "$ciphers"
