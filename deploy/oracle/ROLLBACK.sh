#!/bin/sh
# Roll the Vaultwarden deploy on e2-01 back to a BACKUP.sh snapshot.
# Restores compose + .env + /data from B, restarts, waits for /alive.
# If B has no data (first deploy), it stops the stack and leaves data in place.
#
# Required: B (backup directory produced by BACKUP.sh). Refusing to guess.
# Optional: D (deploy dir; default /srv/edgar/vaultwarden)
# Optional: ALIVE (default http://10.77.0.5:8222/alive)
#
#   sudo B=/srv/edgar/backups/vaultwarden-predeploy-YYYYmmdd-HHMMSS sh deploy/oracle/ROLLBACK.sh
#
# Public DNS/tunnel rollback (only if removing the service entirely):
#   1. Restore tunnel "Contabo" config from the pre-change snapshot (version 65,
#      no vault.edgars.tools rule). The file has no tokens or credentials.
#      It is not in this public repo (it lists internal hostnames). Copies:
#        YouTrack EDG2-166 attachment: tunnel-contabo-before-20261206-v65.json
#          https://edgars.youtrack.cloud/issue/EDG2-166
#        Contabo: /srv/edgar/backups/vaultwarden-ops/tunnel-contabo-before-20261206-v65.json
#   2. Delete the DNS CNAME vault.edgars.tools.
#
# Service rollback (this script) does not touch DNS or the tunnel.
set -eu
die() { printf '%s\n' "$1" >&2; exit 1; }
D=${D:-/srv/edgar/vaultwarden}
ALIVE=${ALIVE:-http://10.77.0.5:8222/alive}
[ -n "${B:-}" ] || die "abort: B is required (BACKUP.sh output dir)"
case $D$B in *[!A-Za-z0-9_./-]*) die "abort: D/B contain unsupported characters" ;; esac
[ -d "$B" ] || die "abort: B does not exist"
case $ALIVE in http://10.77.0.5:*/alive|http://127.0.0.1:*/alive) ;; *) die "abort: ALIVE must be a private /alive URL" ;; esac

if [ ! -d "$B/data" ]; then
  docker compose -f "$D/docker-compose.yml" --project-directory "$D" down || true
  printf 'rollback: no previous data in %s; stack stopped, %s/data left untouched\n' "$B" "$D"
  exit 0
fi

# keep what we are replacing
umask 077
R=$D.rollback-replaced-$(date +%Y%m%d-%H%M%S)
mkdir -p "$R"
docker compose -f "$D/docker-compose.yml" --project-directory "$D" down
mv "$D/data" "$R/data"
cp -p "$D/docker-compose.yml" "$R/" 2>/dev/null || true
cp -p "$D/.env" "$R/.env" 2>/dev/null || true

cp -p "$B/docker-compose.yml" "$D/docker-compose.yml"
[ -f "$B/.env" ] && cp -p "$B/.env" "$D/.env"
cp -a "$B/data" "$D/data"
docker compose -f "$D/docker-compose.yml" --project-directory "$D" up -d

code=000; i=0
while [ "$i" -lt 15 ]; do
  code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 3 "$ALIVE" || true)
  [ "$code" = 200 ] && break
  i=$((i + 1)); sleep 2
done
[ "$code" = 200 ] || die "abort: /alive returned $code (replaced state kept in $R)"
printf 'rollback: restored from %s\nreplaced state kept in: %s\nalive: %s\n' "$B" "$R" "$code"
