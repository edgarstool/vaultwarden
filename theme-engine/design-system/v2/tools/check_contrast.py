#!/usr/bin/env python3
"""Compute WCAG 2.1 contrast for EDGAR Vault Design System v2 tokens."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKENS = ROOT / "tokens.json"
REPORT = ROOT / "contrast-report.json"

PAIRS = [
    ("text", "bg", 4.5, "Primary text on canvas"),
    ("text", "surface", 4.5, "Primary text on surface"),
    ("text", "surface-raised", 4.5, "Primary text on raised surface"),
    ("text-secondary", "bg", 4.5, "Secondary text on canvas"),
    ("text-secondary", "surface", 4.5, "Secondary text on surface"),
    ("text-muted", "bg", 4.5, "Muted text on canvas"),
    ("text-muted", "surface", 4.5, "Muted text on surface"),
    ("primary-ink", "primary", 4.5, "Primary button label"),
    ("primary-ink", "primary-hover", 4.5, "Primary button hover label"),
    ("focus", "bg", 3.0, "Focus ring on canvas"),
    ("focus", "surface", 3.0, "Focus ring on surface"),
    ("border-strong", "bg", 3.0, "Input boundary on canvas"),
    ("border-strong", "surface", 3.0, "Input boundary on surface"),
    ("danger", "surface", 4.5, "Danger text on surface"),
    ("warning", "surface", 4.5, "Warning text on surface"),
    ("success", "surface", 4.5, "Success text on surface"),
    ("lavender", "surface", 4.5, "Lavender accent text on surface"),
    ("cream", "surface", 4.5, "Cream accent text on surface"),
    ("mint", "surface", 4.5, "Mint accent text on surface"),
]


def luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    channels = [int(value[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(foreground: str, background: str) -> float:
    high, low = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def main() -> int:
    colors = json.loads(TOKENS.read_text(encoding="utf-8"))["color"]
    rows = []
    for foreground, background, minimum, usage in PAIRS:
        measured = round(contrast(colors[foreground], colors[background]), 2)
        rows.append({
            "foreground": foreground,
            "background": background,
            "foreground_hex": colors[foreground],
            "background_hex": colors[background],
            "usage": usage,
            "minimum": minimum,
            "measured": measured,
            "pass": measured >= minimum,
        })
    report = {
        "standard": "WCAG 2.1",
        "method": "Relative luminance (sRGB), (L1 + 0.05) / (L2 + 0.05)",
        "source": "tokens.json",
        "passed": all(row["pass"] for row in rows),
        "summary": {"checks": len(rows), "passed": sum(row["pass"] for row in rows), "failed": sum(not row["pass"] for row in rows)},
        "checks": rows,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
