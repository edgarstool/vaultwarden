#!/usr/bin/env python3
"""W22-B token builder: generates tokens/<theme>.json + .css for the four
EDGAR Vault design themes from one source of truth (THEMES), and prints the
measured WCAG 2.x contrast ratios for review in spec.md.

Run:  python3 tools/build_tokens.py
Reproducible — edit THEMES and re-run to regenerate all 8 token files.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = ROOT / "tokens"

# ---------------------------------------------------------------- color math

def _srgb_to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * _srgb_to_lin(r) + 0.7152 * _srgb_to_lin(g) + 0.0722 * _srgb_to_lin(b)

def contrast(fg: str, bg: str) -> float:
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)

# ---------------------------------------------------------------- themes

F_SANS = '"Inter", "Segoe UI", system-ui, -apple-system, "Noto Sans", sans-serif'
F_DISPLAY_MAGIC = '"Segoe Script", "Bradley Hand", "Comic Sans MS", cursive'
F_DISPLAY_SERIF = 'Georgia, "Times New Roman", "Noto Serif", serif'
F_SANS_WIDE = '"Bahnschrift", "Inter", "Segoe UI", system-ui, sans-serif'
F_MONO = 'ui-monospace, "Cascadia Code", "SF Mono", Menlo, Consolas, monospace'

def theme(
    slug, label_en, label_zh, mood,
    bg, surface, surface2, text, text_muted, primary, primary_contrast,
    accent, success, warning, danger, border,
    font_sans, font_display, font_mono, display_weight, display_spacing,
    radius_sm, radius_md, radius_lg, radius_pill,
    shadow_sm, shadow_md, shadow_lg, shadow_glow,
    motion_duration_fast, motion_duration_base, motion_duration_slow,
    motion_ease, motion_ease_spring, motion_lift,
    focus_ring,
):
    return dict(
        slug=slug, label_en=label_en, label_zh=label_zh, mood=mood,
        color={
            "bg": bg, "surface": surface, "surface-2": surface2,
            "text": text, "text-muted": text_muted,
            "primary": primary, "primary-contrast": primary_contrast,
            "accent": accent, "success": success, "warning": warning,
            "danger": danger, "border": border, "focus-ring": focus_ring,
        },
        font={
            "family-sans": font_sans, "family-display": font_display,
            "family-mono": font_mono,
            "size-xs": "0.75rem", "size-sm": "0.875rem", "size-md": "1rem",
            "size-lg": "1.25rem", "size-xl": "1.5rem", "size-2xl": "2rem",
            "weight-normal": "400", "weight-medium": "500",
            "weight-bold": "700", "display-weight": display_weight,
            "display-letter-spacing": display_spacing,
            "line-height-tight": "1.2", "line-height-base": "1.6",
        },
        radius={"sm": radius_sm, "md": radius_md, "lg": radius_lg, "pill": radius_pill},
        shadow={"sm": shadow_sm, "md": shadow_md, "lg": shadow_lg, "glow": shadow_glow},
        motion={
            "duration-fast": motion_duration_fast,
            "duration-base": motion_duration_base,
            "duration-slow": motion_duration_slow,
            "ease-standard": motion_ease,
            "ease-spring": motion_ease_spring,
            "lift": motion_lift,
        },
    )

THEMES = [
    theme(
        "girl-magic", "Girl Magic", "少女魔法",
        "柔和粉紫、糖果光暈、溫柔魔法感",
        bg="#FFF5FA", surface="#FFFFFF", surface2="#FDEBF4",
        text="#4A2140", text_muted="#8A5F84",
        primary="#C2417E", primary_contrast="#FFFFFF",
        accent="#8E5BD9", success="#227A55", warning="#9A6A08",
        danger="#C22F4A", border="#F2CFE2", focus_ring="#8E5BD9",
        font_sans=F_SANS, font_display=F_DISPLAY_MAGIC, font_mono=F_MONO,
        display_weight="700", display_spacing="0.01em",
        radius_sm="8px", radius_md="14px", radius_lg="20px", radius_pill="999px",
        shadow_sm="0 1px 3px rgba(194, 65, 126, 0.10)",
        shadow_md="0 4px 14px rgba(194, 65, 126, 0.16)",
        shadow_lg="0 12px 32px rgba(142, 91, 217, 0.20)",
        shadow_glow="0 0 0 4px rgba(194, 65, 126, 0.14)",
        motion_duration_fast="120ms", motion_duration_base="220ms", motion_duration_slow="420ms",
        motion_ease="cubic-bezier(0.33, 1, 0.68, 1)",
        motion_ease_spring="cubic-bezier(0.34, 1.56, 0.64, 1)",
        motion_lift="translateY(-2px) scale(1.02)",
    ),
    theme(
        "star-neon", "Star Neon", "星際霓虹",
        "深空底色、霓虹青與洋紅、玻璃質感光暈",
        bg="#0B0E1A", surface="#141A2E", surface2="#1D2540",
        text="#E8EDFF", text_muted="#93A0CB",
        primary="#33E1FF", primary_contrast="#06121B",
        accent="#FF4FD8", success="#3DF2A6", warning="#FFD166",
        danger="#FF5C7A", border="#2B3558", focus_ring="#33E1FF",
        font_sans=F_SANS_WIDE, font_display=F_SANS_WIDE, font_mono=F_MONO,
        display_weight="700", display_spacing="0.08em",
        radius_sm="4px", radius_md="8px", radius_lg="14px", radius_pill="999px",
        shadow_sm="0 1px 3px rgba(0, 0, 0, 0.5)",
        shadow_md="0 6px 18px rgba(0, 0, 0, 0.55)",
        shadow_lg="0 14px 40px rgba(0, 0, 0, 0.6)",
        shadow_glow="0 0 14px rgba(51, 225, 255, 0.45), 0 0 40px rgba(255, 79, 216, 0.18)",
        motion_duration_fast="100ms", motion_duration_base="180ms", motion_duration_slow="360ms",
        motion_ease="cubic-bezier(0.2, 0, 0, 1)",
        motion_ease_spring="cubic-bezier(0.34, 1.4, 0.64, 1)",
        motion_lift="translateY(-2px)",
    ),
    theme(
        "winter-tale", "Winter Tale", "冬季童話",
        "冰藍雪白、銀色細節、安靜清透",
        bg="#F2F7FB", surface="#FFFFFF", surface2="#E7F0F8",
        text="#1E3A55", text_muted="#54748F",
        primary="#33699B", primary_contrast="#FFFFFF",
        accent="#2E739F", success="#3D7D5D", warning="#9C6B18",
        danger="#B03A2E", border="#CFE0ED", focus_ring="#33699B",
        font_sans=F_SANS, font_display=F_DISPLAY_SERIF, font_mono=F_MONO,
        display_weight="400", display_spacing="0.02em",
        radius_sm="6px", radius_md="12px", radius_lg="18px", radius_pill="999px",
        shadow_sm="0 1px 3px rgba(30, 58, 85, 0.10)",
        shadow_md="0 5px 16px rgba(30, 58, 85, 0.14)",
        shadow_lg="0 12px 30px rgba(30, 58, 85, 0.18)",
        shadow_glow="0 0 0 4px rgba(111, 168, 204, 0.25)",
        motion_duration_fast="140ms", motion_duration_base="240ms", motion_duration_slow="480ms",
        motion_ease="cubic-bezier(0.45, 0, 0.55, 1)",
        motion_ease_spring="cubic-bezier(0.34, 1.3, 0.64, 1)",
        motion_lift="translateY(-1px)",
    ),
    theme(
        "forest-sprite", "Forest Sprite", "森林精靈",
        "苔蘚綠、大地暖褐、葉隙光斑",
        bg="#F4F7F0", surface="#FFFFFF", surface2="#E8EFE2",
        text="#26331F", text_muted="#64745B",
        primary="#3F6D33", primary_contrast="#FFFFFF",
        accent="#8F5527", success="#3F6D33", warning="#8F6410",
        danger="#A93B2A", border="#D3DEC9", focus_ring="#3F6D33",
        font_sans=F_SANS, font_display=F_DISPLAY_SERIF, font_mono=F_MONO,
        display_weight="600", display_spacing="0em",
        radius_sm="6px", radius_md="10px", radius_lg="16px", radius_pill="20px",
        shadow_sm="0 1px 3px rgba(38, 51, 31, 0.12)",
        shadow_md="0 5px 14px rgba(38, 51, 31, 0.16)",
        shadow_lg="0 12px 28px rgba(63, 109, 51, 0.22)",
        shadow_glow="0 0 0 4px rgba(181, 113, 63, 0.18)",
        motion_duration_fast="140ms", motion_duration_base="260ms", motion_duration_slow="500ms",
        motion_ease="cubic-bezier(0.4, 0, 0.2, 1)",
        motion_ease_spring="cubic-bezier(0.34, 1.35, 0.64, 1)",
        motion_lift="translateY(-2px)",
    ),
]

# pairs measured per theme: (label, fg, bg, large-text-ok?)
def contrast_pairs(t: dict):
    c = t["color"]
    return [
        ("body text / surface", c["text"], c["surface"]),
        ("body text / bg", c["text"], c["bg"]),
        ("muted text / surface", c["text-muted"], c["surface"]),
        ("primary button text / primary", c["primary-contrast"], c["primary"]),
        ("primary as text / surface", c["primary"], c["surface"]),
        ("accent as text / surface", c["accent"], c["surface"]),
        ("success as text / surface", c["success"], c["surface"]),
        ("warning as text / surface", c["warning"], c["surface"]),
        ("danger as text / surface", c["danger"], c["surface"]),
        ("focus ring vs surface (UI 3:1)", c["focus-ring"], c["surface"]),
        ("border (decorative — WCAG exempts)", c["border"], c["surface"]),
    ]

def css_vars(t: dict) -> list[str]:
    out = []
    for group, prefix in (("color", "color"), ("font", "font"), ("radius", "radius"), ("shadow", "shadow"), ("motion", "motion")):
        for k, v in t[group].items():
            key = k.replace(f"{prefix}-", "", 1) if prefix in ("color", "font") and k.startswith(f"{prefix}-") else k
            out.append(f"  --{prefix}-{key}: {v};")
    return out

def write_tokens(t: dict) -> None:
    slug = t["slug"]
    data = {
        "name": slug,
        "label_en": t["label_en"], "label_zh": t["label_zh"], "mood": t["mood"],
        "version": "1.0.0",
        "prefix": f"edgar-{slug}",
        "tokens": {
            "color": t["color"], "font": t["font"], "radius": t["radius"],
            "shadow": t["shadow"], "motion": t["motion"],
        },
        "accessibility": {
            "standard": "WCAG 2.1 AA",
            "text_min_contrast": 4.5,
            "large_text_min_contrast": 3.0,
            "ui_component_min_contrast": 3.0,
            "measured": {label: round(contrast(fg, bg), 2) for label, fg, bg in contrast_pairs(t)},
        },
        "license": "Original tokens created for W22-B; CC0-1.0. Font stacks use system fonts only.",
    }
    (TOKENS / f"{slug}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        f"/* EDGAR Vault design tokens — {t['label_en']} ({t['label_zh']})",
        f"   mood: {t['mood']}",
        "   Original work for W22-B, CC0-1.0. System font stacks only (offline-safe).",
        "   Usage: apply the .edgar-" + slug + " class (or copy the variables) to any container. */",
        "",
        f".edgar-{slug} {{",
    ]
    lines += css_vars(t)
    lines.append("}")
    (TOKENS / f"{slug}.css").write_text("\n".join(lines) + "\n", encoding="utf-8")

def main() -> None:
    TOKENS.mkdir(parents=True, exist_ok=True)
    for t in THEMES:
        write_tokens(t)
        print(f"\n=== {t['slug']} — {t['label_en']} / {t['label_zh']} ===")
        for label, fg, bg in contrast_pairs(t):
            r = contrast(fg, bg)
            aa = "AA" if r >= 4.5 else ("AA-large/UI" if r >= 3.0 else "FAIL")
            print(f"  {label:34s} #{fg.upper()[1:]} on #{bg.upper()[1:]}  {r:5.2f}:1  {aa}")

if __name__ == "__main__":
    main()
