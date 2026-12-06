# EDGAR Vaultwarden · 升級與回滾

已併入 `docs/edgar/deployment/RUNBOOK.md`（升級、回滾、完全移除）。重點：

- 正式環境釘具體 tag（目前 `vaultwarden/server:1.37.5`），不用 `latest`。
- 任何變更前先 `sudo sh deploy/oracle/BACKUP.sh`；回滾用 `sudo B=<備份目錄> sh deploy/oracle/ROLLBACK.sh`。
- 資料庫是 SQLite（決策 B）；備份用 `sqlite3 .backup` 線上快照，見 `scripts/vw-backup.sh`。
