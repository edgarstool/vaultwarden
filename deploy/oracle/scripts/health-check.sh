#!/bin/sh
# EDGAR Vaultwarden · 手動健康檢查（任何有網路的機器都可跑；不需要密碼）
set -u
ok=0
c=$(curl -s -o /dev/null -m 10 -w '%{http_code}' https://vault.edgars.tools/alive); echo "alive: $c"; [ "$c" = 200 ] || ok=1
r=$(curl -s -o /dev/null -m 10 -w '%{http_code}' -X POST -H 'Content-Type: application/json' \
  -d '{"email":"signup-probe@example.invalid","name":"probe","masterPasswordHash":"x","key":"x","kdf":0,"kdfIterations":600000,"keys":{"publicKey":"x","encryptedPrivateKey":"x"}}' \
  https://vault.edgars.tools/identity/accounts/register); echo "open signup (expect 4xx): $r"
case $r in 4*) ;; *) ok=1 ;; esac
a=$(curl -s -o /dev/null -m 10 -w '%{http_code}' https://vault.edgars.tools/admin); echo "admin login page: $a"
exit $ok
