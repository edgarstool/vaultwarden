#!/usr/bin/env bash
# EDGAR Vaultwarden · B2 加密備份腳本
# 功能：每日自動備份 PostgreSQL + 附件到 Backblaze B2，支援 restore-test
# 使用方式：
#   ./backup-b2.sh backup          # 執行備份
#   ./backup-b2.sh restore <file>   # 還原指定備份
#   ./backup-b2.sh list             # 列出 B2 備份
#   ./backup-b2.sh test-restore     # 測試還原（不實際執行）
set -euo pipefail

# ─── 設定（由 docker-compose 環境變數注入）───
B2_ENDPOINT="${B2_ENDPOINT:-https://s3.us-west-002.backblazeb2.com}"
B2_ACCESS_KEY="${B2_ACCESS_KEY:?請設定 B2_ACCESS_KEY}"
B2_SECRET_KEY="${B2_SECRET_KEY:?請設定 B2_SECRET_KEY}"
B2_BUCKET="${B2_BUCKET:-edgar-vaultwarden-backup}"
BACKUP_PREFIX="${BACKUP_PREFIX:-backups}"
TMPDIR="${TMPDIR:-/tmp}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
COMPOSE_DIR="${COMPOSE_DIR:-$(cd "$(dirname "$0")/../deploy/oracle" && pwd)}"

# ─── 顏色輸出 ───
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*"; }

# ─── 初始化 mc alias ───
init_mc() {
    if ! command -v mc &>/dev/null; then
        log_error "minio-client (mc) not found. Install from https://min.io/docs/minio/linux/reference/minio-client.html"
        exit 1
    fi
    mc alias set edgar-b2 "$B2_ENDPOINT" "$B2_ACCESS_KEY" "$B2_SECRET_KEY" --quiet
    # 確保 bucket 存在
    mc mb "edgar-b2/$B2_BUCKET" --ignore-existing --quiet
}

# ─── 備份流程 ───
do_backup() {
    local timestamp
    timestamp=$(date +%Y%m%dT%H%M)
    local backup_dir="$TMPDIR/vw-backup-$timestamp"
    mkdir -p "$backup_dir"

    log_info "Starting backup: $timestamp"

    # 1. PostgreSQL 備份
    log_info "Dumping PostgreSQL..."
    if docker compose -f "$COMPOSE_DIR/docker-compose.yml" exec -T postgres \
        pg_dump -U vaultwarden --format=custom --no-owner vaultwarden \
        > "$backup_dir/db-$timestamp.dump" 2>/dev/null; then
        log_info "PostgreSQL dump complete"
    else
        log_error "PostgreSQL dump failed"
        rm -rf "$backup_dir"
        exit 1
    fi

    # 2. 附件備份（從 volume 複製）
    log_info "Backing up attachments..."
    if [ -d "/srv/edgar/data/vaultwarden/attachments" ]; then
        tar czf "$backup_dir/attachments-$timestamp.tar.gz" -C /srv/edgar/data/vaultwarden attachments
        log_info "Attachments backed up"
    else
        log_warn "Attachments dir not found, skipping"
    fi

    # 3. 上傳到 B2（加密传输由 B2 服務端加密處理）
    log_info "Uploading to B2..."
    mc cp "$backup_dir/db-$timestamp.dump" "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/db-$timestamp.dump"
    if [ -f "$backup_dir/attachments-$timestamp.tar.gz" ]; then
        mc cp "$backup_dir/attachments-$timestamp.tar.gz" "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/attachments-$timestamp.tar.gz"
    fi

    # 4. 寫入 manifest
    cat > "$backup_dir/manifest.json" <<EOF
{
  "timestamp": "$timestamp",
  "db_file": "db-$timestamp.dump",
  "attachments_file": "attachments-$timestamp.tar.gz",
  "vaultwarden_version": "$(docker compose -f "$COMPOSE_DIR/docker-compose.yml" ps vaultwarden | grep -oP 'vaultwarden/server:\K[^ ]*' || echo 'unknown')",
  "db_size_bytes": $(stat -c%s "$backup_dir/db-$timestamp.dump"),
  "sha256_db": "$(sha256sum "$backup_dir/db-$timestamp.dump" | cut -d' ' -f1)",
  "attachments_size_bytes": $([ -f "$backup_dir/attachments-$timestamp.tar.gz" ] && stat -c%s "$backup_dir/attachments-$timestamp.tar.gz" || echo 0),
  "sha256_attachments": "$([ -f "$backup_dir/attachments-$timestamp.tar.gz" ] && sha256sum "$backup_dir/attachments-$timestamp.tar.gz" | cut -d' ' -f1 || echo '')"
}
EOF
    mc cp "$backup_dir/manifest.json" "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/manifest-$timestamp.json"

    # 5. 清理本地臨時檔
    rm -rf "$backup_dir"

    # 6. 過期刪除
    log_info "Applying retention: $RETENTION_DAYS days"
    mc find "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX" --older-than "${RETENTION_DAYS}d" --exec "mc rm {}"

    log_info "Backup complete: edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/db-$timestamp.dump"
}

# ─── 列出備份 ───
list_backups() {
    init_mc
    mc ls "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/"
}

# ─── 還原流程 ───
do_restore() {
    local file="$1"
    init_mc

    log_warn "RESTORING from $file — this will OVERWRITE current database"
    read -p "Type 'YES RESTORE' to confirm: " confirm
    if [ "$confirm" != "YES RESTORE" ]; then
        log_info "Aborted"
        exit 1
    fi

    local restore_dir="$TMPDIR/vw-restore-$$"
    mkdir -p "$restore_dir"

    log_info "Downloading $file..."
    mc cp "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/$file" "$restore_dir/"

    log_info "Stopping Vaultwarden..."
    docker compose -f "$COMPOSE_DIR/docker-compose.yml" stop vaultwarden

    log_info "Restoring PostgreSQL..."
    docker compose -f "$COMPOSE_DIR/docker-compose.yml" exec -T postgres \
        pg_restore -U vaultwarden --clean --if-exists --dbname=vaultwarden < "$restore_dir/$file"

    log_info "Starting Vaultwarden..."
    docker compose -f "$COMPOSE_DIR/docker-compose.yml" start vaultwarden

    rm -rf "$restore_dir"
    log_info "Restore complete"
}

# ─── 測試還原驗證 ───
test_restore() {
    init_mc
    log_info "Finding latest backup for test restore..."
    local latest
    latest=$(mc ls "edgar-b2/$B2_BUCKET/$BACKUP_PREFIX/" | grep '\.dump$' | sort -r | head -1 | awk '{print $NF}')
    if [ -z "$latest" ]; then
        log_error "No backups found"
        exit 1
    fi
    log_info "Latest: $latest"
    log_info "Test restore requires manual confirmation — run: $0 restore $(basename $latest)"
}

# ─── Main ───
case "${1:-}" in
    backup)     init_mc; do_backup ;;
    list)       init_mc; list_backups ;;
    restore)    [ -z "${2:-}" ] && { echo "Usage: $0 restore <file>"; exit 1; }; do_restore "$2" ;;
    test-restore) test_restore ;;
    *)          echo "Usage: $0 {backup|list|restore <file>|test-restore}"; exit 1 ;;
esac
