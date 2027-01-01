# Vaultwarden Upstream Watch — Workflow (W22-D)

Read-only monitoring of **official public sources** for upstream changes that
affect the Vaultwarden deployment surface (backend releases, security
advisories, and web-vault style/SCSS mechanism changes). This workflow does
**not** connect to any real Vaultwarden instance, credential store, or vault data.

## 1. Sources (all official, all public)

| # | Source | URL | What it answers |
|---|--------|-----|-----------------|
| 1 | Vaultwarden releases | `https://api.github.com/repos/dani-garcia/vaultwarden/releases` | New versions, upgrade notes, embedded security-fix GHSA list |
| 2 | Vaultwarden security advisories | `https://api.github.com/repos/dani-garcia/vaultwarden/security-advisories` | Published GHSA advisories with severity |
| 3 | Bitwarden clients web SCSS | `https://api.github.com/repos/bitwarden/clients/commits?path=apps/web/src/scss` | Style/SCSS mechanism changes in the web vault UI that Vaultwarden serves (e.g. the 2026-05 "Remove SASS from apps/web" commit) |
| 4 | Vaultwarden SCSS mechanism | `https://api.github.com/repos/dani-garcia/vaultwarden/commits?path=src/static/templates/scss` | SCSS template changes compiled into the served UI (e.g. passkey CSS fixes) |
| 5 | Vaultwarden `src/static/scripts` commits | `https://api.github.com/repos/dani-garcia/vaultwarden/commits?path=src/static/scripts` | Admin-panel CSS/JS/template changes shipped in the repo itself |

Authentication: none. Anonymous GitHub REST API (60 req/h rate limit is ample
for ≤ 5 requests per run).

## 2. Frequency

Recommended cadence: **once per working day** (GitHub advisories and releases
cluster around release days; SCSS mechanism changes are slow-moving).
Escalation trigger: if source 1 or 2 returns a `critical`/`high` advisory,
re-run same day and treat the digest as an actionable alert.

## 3. Deduplication

- Every item gets a stable ID: `<source>:<tag|GHSA|commit-sha>`.
- `watch.py --state state.json` persists seen IDs; subsequent runs report only
  new items.
- `--dry-run` ignores state entirely and re-reports the full window (used for
  sample digests and smoke tests).

## 4. Severity model

| Severity | Definition | Report urgency |
|----------|------------|----------------|
| critical | Advisory severity `critical`, or release notes say "strongly advise updating" with a `high` score | Immediate, page/hand-off |
| high | Advisory severity `high` (≥ 7.0) | Same-day digest |
| medium | Advisory severity `medium`; routine security releases | Weekly roll-up |
| low | Advisory severity `low`; SCSS/static styling commits | Weekly roll-up, informational |

SCSS/static commits never exceed `low` unless they rename the web-vault build
inputs Vaultwarden depends on (judge by commit message, e.g. "Remove SASS from
apps/web").

## 5. Report format

One markdown digest per run (see `sample-digest.md`), sections in order:
Releases → Security advisories → Web-vault SCSS/SASS changes (clients repo) →
Vaultwarden SCSS mechanism commits → `src/static` commits → Source errors.
Each advisory line carries `SEVERITY GHSA (CVE) — summary` plus link.
Human-facing summary is 3–6 bullet lines on top of the generated digest.

## 6. Failure handling

- Per-source retries with exponential backoff (3 attempts, 1 s → 2 s → 4 s).
- A failing source is reported in a `## Source errors` section; remaining
  sources still produce a digest.
- Exit code `1` only if **all** sources fail — the digest may be stale and
  should not be trusted for release decisions.
- Rate-limited (HTTP 403/429): back off at least 15 min; do not poll faster
  than once per hour per source.

## 7. Running

```bash
python3 watch.py --dry-run                 # full window, no state
python3 watch.py --state state.json        # incremental, dedup across runs
python3 watch.py --json --out digest.json  # machine-readable
```

Stdlib only (urllib, json, argparse) — no installs, no paid services, no
secrets. Verified: `python3 watch.py --dry-run` exits 0 and produces a
non-empty digest (see `sample-digest.md`).

## 8. Explicit boundaries

- No cronjob registered, no Knowledge/Linear records written (per W22-D scope).
- No contact with any production Vaultwarden, credentials, or vault contents.
- Sources are limited to the four official endpoints above.
