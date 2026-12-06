# EDGAR Vaultwarden · 維運手冊（Phase 1）

| 項目 | 值 |
|---|---|
| 網址 | https://vault.edgars.tools （健康：`/alive`） |
| 主機 | Oracle e2-01（WireGuard 10.77.0.5），`/srv/edgar/vaultwarden` |
| 版本 | `vaultwarden/server:1.37.5`（釘版，不用 latest） |
| 資料庫 | SQLite，`/srv/edgar/vaultwarden/data/db.sqlite3` |
| 公開路徑 | Cloudflare（代理、HTTPS）→ tunnel「Contabo」→ `http://10.77.0.5:8222`（容器只綁 WireGuard 位址） |
| 註冊 | `SIGNUPS_ALLOWED=false`，只能由 /admin 邀請 |
| 管理 token | e2-01 `.env` 只有 argon2id 雜湊；明文在 Contabo `/srv/edgar/secrets/vaultwarden-admin-token`（root 600） |
| 備份 | e2-01 `edgar-vw-backup.timer` 每天 03:30 → `/srv/edgar/backups/vaultwarden`（age 加密、留 14 份） |
| 離站 | Contabo `edgar-vw-offsite.timer` 每天 04:15 拉到 `/srv/edgar/backups/vaultwarden/e2-01`（驗 SHA-256、留 30 份）；每月 1 日自動還原演練 |
| 告警 | Sentry org `edgars-jn` / project `edgar-ops`：uptime monitor（每 5 分鐘打 /alive）＋ cron monitor `vaultwarden-backup`（漏跑、失敗）→ email |
| 解密鑰 | ① Contabo `/srv/edgar/secrets/vaultwarden-backup-age.key`（root 600）② 既有備份公鑰 `age1np0y8f…` 的私鑰（在 1Password） |

## 常用指令
```sh
# e2-01
D=/srv/edgar/vaultwarden; sudo docker compose -f $D/docker-compose.yml --project-directory $D ps
sudo systemctl start edgar-vw-backup.service && sudo journalctl -u edgar-vw-backup -n 3 -o cat
# Contabo
sudo systemctl start edgar-vw-offsite.service && sudo journalctl -u edgar-vw-offsite -n 3 -o cat
sudo /usr/local/sbin/edgar-vw-restore-test          # 手動還原演練（不碰正式服務）
sh deploy/oracle/scripts/health-check.sh            # /alive；在 e2-01 上再只讀檢查 SIGNUPS_ALLOWED=false
```

## 升級（例：1.37.5 → 1.37.6）
1. 看 release notes：https://github.com/dani-garcia/vaultwarden/releases
2. `sudo sh deploy/oracle/BACKUP.sh`（記下輸出的 B）
3. 改 compose 的 image tag → `docker compose pull && docker compose up -d` → `/alive` 200
4. 有問題（B 必須是步驟 2 印出的目錄，不猜）：
   `sudo B=/srv/edgar/backups/vaultwarden-predeploy-<時間戳> sh deploy/oracle/ROLLBACK.sh`

## 完全移除（回到部署前）
1. e2-01：`docker compose down`（資料留在 `data/`）、`systemctl disable --now edgar-vw-backup.timer`
2. Contabo：`systemctl disable --now edgar-vw-offsite.timer`
3. Cloudflare：把 tunnel「Contabo」的 ingress 恢復成部署前版本 65（沒有 vault.edgars.tools 那條），再刪 DNS CNAME `vault`。
   部署前快照（已確認不含 token 或憑證；倉儲是公開的，所以這份列有內部主機名稱的檔案不放 repo）：
   - YouTrack 附件：https://edgars.youtrack.cloud/issue/EDG2-166 （檔名 tunnel-contabo-before-20261206-v65.json）
   - Contabo：`/srv/edgar/backups/vaultwarden-ops/tunnel-contabo-before-20261206-v65.json`
4. Sentry：停用 2 個 monitor（免費額度各 1 個）
