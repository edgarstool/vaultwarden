#!/usr/bin/env python3
"""Vaultwarden upstream watcher (W22-D).

Read-only checker against OFFICIAL PUBLIC sources only:

  1. Releases   https://api.github.com/repos/dani-garcia/vaultwarden/releases
  2. Advisories https://api.github.com/repos/dani-garcia/vaultwarden/security-advisories
  3. Web-vault style mechanism changes (SCSS/SASS) in the Bitwarden clients repo
     that Vaultwarden serves: https://api.github.com/repos/bitwarden/clients
     (path-filtered to apps/web/src/scss)
  4. Vaultwarden SCSS mechanism commits (src/static/templates/scss — SCSS
     templates compiled at build time)
  5. Vaultwarden repo commits touching src/static/scripts (admin panel CSS/JS)

No credentials, no secrets, no writes to any real Vaultwarden instance.
Never touches a running server; it only reads github.com over HTTPS.

Usage:
  python3 watch.py --dry-run            # report everything seen, write no state
  python3 watch.py --state state.json   # persist seen IDs, next run reports only new items
  python3 watch.py --json               # machine-readable output
  python3 watch.py --help

Exit codes: 0 = at least one source succeeded, 1 = all sources failed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = "dani-garcia/vaultwarden"
CLIENTS_REPO = "bitwarden/clients"
UA = "w22-vaultwarden-watch/0.1 (read-only monitoring; no auth)"

SOURCES = {
    "releases": f"https://api.github.com/repos/{REPO}/releases?per_page=10",
    "advisories": f"https://api.github.com/repos/{REPO}/security-advisories",
    "scss_clients": (
        f"https://api.github.com/repos/{CLIENTS_REPO}/commits"
        "?path=apps/web/src/scss&per_page=10"
    ),
    "scss_vw": (
        f"https://api.github.com/repos/{REPO}/commits"
        "?path=src/static/templates/scss&per_page=10"
    ),
    "static_commits": (
        f"https://api.github.com/repos/{REPO}/commits?path=src/static/scripts&per_page=10"
    ),
}

SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "": 4}


# --------------------------------------------------------------------------- fetch

def _http_get_json(url: str, retries: int = 3, timeout: int = 30):
    """GET a public JSON endpoint with backoff. Raises on final failure."""
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as err:
            last_err = err
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
    raise last_err  # type: ignore[misc]


# --------------------------------------------------------------------------- parsing

def fetch_releases() -> list[dict]:
    data = _http_get_json(SOURCES["releases"])
    out = []
    for rel in data if isinstance(data, list) else []:
        body = rel.get("body") or ""
        sec_fixes = [ln.strip("-* ").strip() for ln in body.splitlines() if "GHSA-" in ln]
        out.append({
            "id": rel.get("tag_name") or rel.get("id"),
            "tag": rel.get("tag_name"),
            "published": rel.get("published_at"),
            "prerelease": bool(rel.get("prerelease")),
            "url": rel.get("html_url"),
            "headline": next((ln for ln in body.splitlines() if ln.strip().startswith("#")), ""),
            "security_fixes": sec_fixes,
        })
    return out


def fetch_advisories() -> list[dict]:
    data = _http_get_json(SOURCES["advisories"])
    out = []
    for adv in data if isinstance(data, list) else []:
        out.append({
            "id": adv.get("ghsa_id"),
            "severity": (adv.get("severity") or "").lower(),
            "cve": adv.get("cve_id") or "CVE pending",
            "published": adv.get("published_at"),
            "summary": adv.get("summary") or "",
            "url": adv.get("html_url") or f"https://github.com/{REPO}/security/advisories/{adv.get('ghsa_id')}",
            "patched": [v.get("patched_versions") for v in (adv.get("vulnerabilities") or [])],
        })
    out.sort(key=lambda a: (SEVERITY_RANK.get(a["severity"], 4), a.get("published") or ""))
    return out


def fetch_scss_commits() -> list[dict]:
    data = _http_get_json(SOURCES["scss_clients"])
    out = []
    for c in data if isinstance(data, list) else []:
        out.append({
            "id": c.get("sha"),
            "date": (c.get("commit") or {}).get("author", {}).get("date"),
            "message": ((c.get("commit") or {}).get("message") or "").splitlines()[0],
            "url": (c.get("html_url") or ""),
        })
    return out


def fetch_static_commits() -> list[dict]:
    data = _http_get_json(SOURCES["static_commits"])
    out = []
    for c in data if isinstance(data, list) else []:
        out.append({
            "id": c.get("sha"),
            "date": (c.get("commit") or {}).get("author", {}).get("date"),
            "message": ((c.get("commit") or {}).get("message") or "").splitlines()[0],
            "url": (c.get("html_url") or ""),
        })
    return out


def fetch_scss_vw_commits() -> list[dict]:
    """Vaultwarden's own SCSS mechanism: SCSS templates compiled at build time
    (src/static/templates/scss/*.scss.hbs)."""
    data = _http_get_json(SOURCES["scss_vw"])
    out = []
    for c in data if isinstance(data, list) else []:
        out.append({
            "id": c.get("sha"),
            "date": (c.get("commit") or {}).get("author", {}).get("date"),
            "message": ((c.get("commit") or {}).get("message") or "").splitlines()[0],
            "url": (c.get("html_url") or ""),
        })
    return out


# --------------------------------------------------------------------------- state / dedup

def load_state(path: Path | None) -> set[str]:
    if not path:
        return set()
    if path.exists():
        try:
            return set(json.loads(path.read_text()).get("seen", []))
        except (json.JSONDecodeError, OSError):
            pass
    return set()


def save_state(path: Path | None, seen: set[str]) -> None:
    if not path:
        return
    path.write_text(json.dumps({"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                "seen": sorted(seen)}, indent=1))


# --------------------------------------------------------------------------- digest

def render_digest(results: dict, new_only: bool, errors: dict) -> str:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"# Vaultwarden upstream digest — {now}", ""]
    if new_only:
        lines.append("Mode: incremental (items below are NEW since last state).")
    else:
        lines.append("Mode: dry-run (no state written).")
    lines.append("")

    rels = results.get("releases", [])
    if rels:
        lines += [f"## Releases ({len(rels)})", ""]
        for r in rels:
            flag = " (pre-release)" if r["prerelease"] else ""
            lines.append(f"- **{r['tag']}** — {r['published']}{flag}")
            if r["headline"]:
                lines.append(f"  - headline: {r['headline'].lstrip('# ').strip()}")
            for fx in r["security_fixes"]:
                lines.append(f"  - security fix: {fx}")
    else:
        lines += ["## Releases", "", "_no data_", ""]

    advs = results.get("advisories", [])
    if advs:
        lines += ["", f"## Security advisories ({len(advs)})", ""]
        for a in advs:
            lines.append(f"- **{a['severity'].upper():8s}** {a['id']} ({a['cve']}) — {a['summary']}")
            lines.append(f"  published {a['published']} · {a['url']}")
    else:
        lines += ["", "## Security advisories", "", "_no data_", ""]

    scss = results.get("scss_commits", [])
    lines += ["", f"## Web-vault SCSS/SASS mechanism changes (bitwarden/clients, apps/web/src/scss) — {len(scss)} recent", ""]
    for c in scss:
        lines.append(f"- {c['date'] or 'n/a'} — {c['message']}")
        if c["url"]:
            lines.append(f"  {c['url']}")
    lines.append("")

    scss_vw = results.get("scss_vw", [])
    lines += [f"## Vaultwarden SCSS mechanism commits (src/static/templates/scss) — {len(scss_vw)} recent", ""]
    for c in scss_vw:
        lines.append(f"- {c['date'] or 'n/a'} — {c['message']}")
        if c["url"]:
            lines.append(f"  {c['url']}")
    lines.append("")

    static = results.get("static_commits", [])
    lines += [f"## Vaultwarden src/static commits (admin panel css/templates) — {len(static)} recent", ""]
    for c in static:
        lines.append(f"- {c['date'] or 'n/a'} — {c['message']}")
        if c["url"]:
            lines.append(f"  {c['url']}")
    lines.append("")
    if errors:
        lines += ["## Source errors", ""]
        for name, err in errors.items():
            lines.append(f"- `{name}`: {err}")
        lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Read-only Vaultwarden upstream watcher (official public sources only).")
    ap.add_argument("--dry-run", action="store_true", help="fetch and report everything; do not read/write state")
    ap.add_argument("--state", type=Path, default=None, help="path to dedup state JSON (e.g. state.json)")
    ap.add_argument("--json", action="store_true", help="emit raw JSON instead of markdown")
    ap.add_argument("--out", type=Path, default=None, help="also write the digest to this file")
    args = ap.parse_args(argv)

    results: dict = {}
    errors: dict = {}
    fetchers = {
        "releases": fetch_releases,
        "advisories": fetch_advisories,
        "scss_commits": fetch_scss_commits,
        "scss_vw": fetch_scss_vw_commits,
        "static_commits": fetch_static_commits,
    }
    for name, fn in fetchers.items():
        try:
            results[name] = fn()
        except Exception as err:  # noqa: BLE001 — report any per-source failure, keep going
            errors[name] = f"{type(err).__name__}: {err}"
            results[name] = []

    # Dedup: within-run always; against state unless dry-run (dry-run ignores state entirely).
    seen = set() if args.dry_run else load_state(args.state)
    new_ids: set[str] = set()
    for name, key in (("releases", "id"), ("advisories", "id"), ("scss_commits", "id"),
                      ("scss_vw", "id"), ("static_commits", "id")):
        fresh = []
        for item in results[name]:
            uid = f"{name}:{item.get(key)}"
            if uid in seen:
                continue
            new_ids.add(uid)
            fresh.append(item)
        results[name] = fresh
    if not args.dry_run and new_ids:
        save_state(args.state, seen | new_ids)

    if args.json:
        payload = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "dry_run": args.dry_run, "results": results, "errors": errors}
        text = json.dumps(payload, indent=2, ensure_ascii=False)
    else:
        text = render_digest(results, new_only=not args.dry_run and bool(seen), errors=errors)
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")

    ok_sources = len(fetchers) - len(errors)
    if ok_sources == 0:
        print("\nERROR: all sources failed; digest may be stale/incomplete.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
