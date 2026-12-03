# EDGAR Vaultwarden · 升級與回滾程序

## 版本升級

```bash
cd /srv/edgar/workspaces/projects/edgarstool-vaultwarden/deploy/oracle

# 1. 備份當前狀態
./../scripts/health-check.sh --json > /tmp/health-pre-upgrade.json
docker compose exec postgres pg_dump -U vaultwarden vaultwarden > /tmp/pre-upgrade-$(date +%Y%m%dT%H%M).sql

# 2. 停止服務
docker compose stop vaultwarden

# 3. 更新映像版本
sed -i 's|vaultwarden/server:1.37.5|vaultwarden/server:1.37.6|' docker-compose.yml

# 4. 啟動並驗證
docker compose up -d vaultwarden
sleep 10
./scripts/health-check.sh

# 5. 等待資料遷移（如有）
docker compose logs -f vaultwarden | grep -E "migration|Migration|DATABASE"
```

## 快速回滾

```bash
cd /srv/edgar/workspaces/projects/edgarstool-vaultwarden/deploy/oracle

# 1. 停止目前版本
docker compose stop vaultwarden

# 2. 恢復舊版本標籤
sed -i 's|vaultwarden/server:1.37.6|vaultwarden/server:1.37.5|' docker-compose.yml

# 3. 啟動舊版本
docker compose up -d vaultwarden
sleep 10
./scripts/health-check.sh
```

## 災難回滾（資料層級）

```bash
# 1. 停止所有服務
docker compose down

# 2. 從 B2 還原最新備份
./../scripts/backup-b2.sh restore <latest-backup-file>

# 3. 啟動並驗證
docker compose up -d
./scripts/health-check.sh
```

## 版本釘選原則

- 正式環境使用具體 tag（`1.37.5`），不使用 `latest`
- 升級前必須有備份且備份 restore-test 通過
- 重大版本升級（major.minor）需先行 staging 驗證
- 使用 `DATABASE_URL=postgresql://`（非 SQLite）以確保 WAL 支援
