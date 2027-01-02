#!/usr/bin/env python3
"""Daily quiet wrapper for the W22-D Vaultwarden upstream watcher.

Runs the official-public-source watcher in incremental mode and prints the
Markdown digest only when new items or source errors are present.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WATCH = ROOT / "watch.py"
STATE = ROOT / "state.json"
DIGEST = ROOT / "digest.md"


def main() -> int:
    proc = subprocess.run(
        [sys.executable, str(WATCH), "--state", str(STATE), "--out", str(DIGEST)],
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr, file=sys.stderr)
        return proc.returncode

    text = DIGEST.read_text(encoding="utf-8")
    counts = [int(n) for n in re.findall(r"^## [^\n]*\((\d+)\)", text, re.MULTILINE)]
    has_errors = "## Source errors" in text
    if has_errors or any(counts):
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
