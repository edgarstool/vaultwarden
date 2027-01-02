# Vaultwarden Upstream Watch — README (W22-D)

Read-only, stdlib-only checker for Vaultwarden upstream releases, security
advisories, and web-vault SCSS/style mechanism changes. **No formal cron was
registered; no Knowledge or Linear records were written** (per task scope) —
this is a portable workflow ready to be promoted later.

## Start

```bash
cd /opt/data/W22/vaultwarden-watch
python3 watch.py --dry-run            # full-window digest, writes nothing
python3 watch.py --state state.json   # incremental mode; dedups across runs
python3 watch.py --json               # machine-readable
```

Exit 0 when at least one source succeeded; exit 1 only if all sources failed.

## Files

| File | Purpose |
|------|---------|
| `watch.py` | The checker (stdlib only: urllib/json/argparse; anonymous GitHub API) |
| `workflow.md` | Sources, frequency, dedup, severity model, report format, failure handling |
| `sample-digest.md` | Real output of one `--dry-run` (2027-01-01): 10 releases, 8 advisories, clients SCSS commits, Vaultwarden SCSS-mechanism commits, static commits |
| `state.json` | (runtime artifact, only created in `--state` mode) seen-item IDs |

## License / authorization boundary

- All five sources are **official public GitHub endpoints** (no auth, no
  scraping behind logins, no third-party aggregators).
- Anonymous GitHub REST usage respects the documented rate limit (60 req/h);
  the tool makes ≤ 5 requests per run.
- The tool performs **zero writes** anywhere except its own optional state
  file and the `--out` path. It never connects to a Vaultwarden server,
  never touches credentials or vault data, and contains no secrets.
- Third-party code: none. Everything here is original, written for W22-D.

## Verified acceptance

- `python3 watch.py --dry-run` → exit 0, non-empty markdown digest.
- Incremental mode → second run reports `0 new` (70 IDs in state).
- Sources: `dani-garcia/vaultwarden` (releases, advisories, SCSS-mechanism
  commits, src/static commits) and `bitwarden/clients` (`apps/web/src/scss`)
  — all official upstream repos.
