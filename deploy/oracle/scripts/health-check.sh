#!/usr/bin/env bash
# EDGAR Vaultwarden · 健康監控腳本
# 用法: ./health-check.sh [--json] [--alert]
set -euo pipefail

COMPOSE_DIR="${COMPOSE_DIR:-$(cd "$(dirname "$0")/../deploy/oracle" && pwd)}"
JSON_MODE=false
ALERT_MODE=false

for arg in "$@"; do
  case $arg in
    --json) JSON_MODE=true ;;
    --alert) ALERT_MODE=true ;;
  esac
done

# 顏色
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'

check() {
  local name="$1" cmd="$2" expected="${3:-0}"
  local rc output
  output=$(eval "$cmd" 2>&1) || rc=$?
  rc=${rc:-0}
  
  if [ "$rc" -eq "$expected" ]; then
    echo -e "${GREEN}✅${NC} $name"
    [ "$JSON_MODE" = true ] && echo "{\"check\":\"$name\",\"status\":\"ok\"}"
    return 0
  else
    echo -e "${RED}❌${NC} $name (rc=$rc, output: ${output:0:100})"
    [ "$JSON_MODE" = true ] && echo "{\"check\":\"$name\",\"status\":\"fail\",\"rc\":$rc}"
    [ "$ALERT_MODE" = true ] && echo "[ALERT] $name failed: ${output:0:80}" >&2
    return 1
  fi
}

echo "=== EDGAR Vaultwarden Health Check ==="
echo "Time: $(date -Iseconds)"
echo ""

# 1. Vaultwarden HTTP /health
check "Vaultwarden /health" \
  "curl -sf --max-time 3 http://localhost:8222/admin" \
  0 || true

# 2. PostgreSQL
check "PostgreSQL" \
  "docker compose -f $COMPOSE_DIR/docker-compose.yml exec -T postgres pg_isready -U vaultwarden" \
  0 || true

# 3. Redis
check "Redis" \
  "docker compose -f $COMPOSE_DIR/docker-compose.yml exec -T redis redis-cli ping | grep -q PONG" \
  0 || true

# 4. Agent Broker
check "Agent Broker /health" \
  "curl -sf --max-time 3 http://localhost:8443/health" \
  0 || true

# 5. Disk space (warning if >85%)
disk_pct=$(df / | tail -1 | awk '{print $5}' | tr -d '%')
if [ "$disk_pct" -gt 85 ]; then
  echo -e "${YELLOW}⚠️${NC} Disk usage: ${disk_pct}% (>85%)"
else
  echo -e "${GREEN}✅${NC} Disk usage: ${disk_pct}%"
fi

# 6. B2 backup age (check latest backup)
if mc ls edgar-b2/edgar-vaultwarden-backup/backups/ 2>/dev/null | grep -q '\.dump$'; then
  latest=$(mc ls edgar-b2/edgar-vaultwarden-backup/backups/ | grep '\.dump$' | sort -r | head -1 | awk '{print $NF}')
  echo -e "${GREEN}✅${NC} Latest backup: $latest"
else
  echo -e "${YELLOW}⚠️${NC} No B2 backups found"
fi

echo ""
echo "=== Health check complete ==="
