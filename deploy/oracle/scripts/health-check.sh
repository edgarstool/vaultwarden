#!/bin/sh
# EDGAR Vaultwarden · 手動健康檢查
# 不建立帳號、不寫入設定、不印出 .env。
#
# 任何機器：https://vault.edgars.tools/alive 必須 200。
# 在部署主機上（預設 D=/srv/edgar/vaultwarden）：只讀檢查 compose 把
# SIGNUPS_ALLOWED 釘成 false，且 .env 沒有把它改成 true。
# 可選：GET /admin 只看登入頁是否回應，不會登入。
set -u
ok=0
ALIVE_URL=${ALIVE_URL:-https://vault.edgars.tools/alive}
ADMIN_URL=${ADMIN_URL:-https://vault.edgars.tools/admin}
D=${D:-/srv/edgar/vaultwarden}

c=$(curl -s -o /dev/null -m 10 -w '%{http_code}' "$ALIVE_URL" || true)
printf 'alive: %s\n' "$c"
[ "$c" = 200 ] || ok=1

if [ -f "$D/docker-compose.yml" ]; then
  if grep -Eq 'SIGNUPS_ALLOWED:[[:space:]]*"false"' "$D/docker-compose.yml"; then
    printf 'compose SIGNUPS_ALLOWED=false: ok\n'
  else
    printf 'compose SIGNUPS_ALLOWED=false: missing\n'
    ok=1
  fi
  if [ -f "$D/.env" ]; then
    # 只判斷有沒有把註冊打開；不印出 .env 內容
    if grep -Eq '^[[:space:]]*SIGNUPS_ALLOWED=(true|TRUE|True|1)[[:space:]]*$' "$D/.env"; then
      printf 'env SIGNUPS_ALLOWED override: true (fail)\n'
      ok=1
    else
      printf 'env SIGNUPS_ALLOWED override: none\n'
    fi
  else
    printf 'env: none (compose default applies)\n'
  fi
else
  printf 'host compose: skipped (D=%s not present; run on e2-01 to check SIGNUPS_ALLOWED)\n' "$D"
fi

a=$(curl -s -o /dev/null -m 10 -w '%{http_code}' "$ADMIN_URL" || true)
printf 'admin login page: %s\n' "$a"

exit $ok
