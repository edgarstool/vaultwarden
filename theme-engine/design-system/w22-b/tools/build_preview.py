#!/usr/bin/env python3
"""W22-B preview builder: renders preview.html from tokens/*.json so the
preview always matches the shipped tokens. Fully offline (no external URLs).
Run:  python3 tools/build_preview.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = ROOT / "tokens"

SECTIONS = ["girl-magic", "star-neon", "winter-tale", "forest-sprite"]

ASSETS = {
    "girl-magic": "assets/girl-magic/sparkle-mark.svg",
    "star-neon": "assets/star-neon/neon-constellation.svg",
    "winter-tale": "assets/winter-tale/frost-snowflake.svg",
    "forest-sprite": "assets/forest-sprite/leaf-sprite.svg",
}


def theme_css_block(t: dict) -> str:
    lines = [f".theme-{t['name']} {{"]
    for group in ("color", "font", "radius", "shadow", "motion"):
        for k, v in t["tokens"][group].items():
            lines.append(f"  --{group}-{k}: {v};")
    lines.append("}")
    return "\n".join(lines)


def swatches(t: dict) -> str:
    cells = []
    for k, v in t["tokens"]["color"].items():
        cells.append(
            f'<div class="swatch"><span class="chip" style="background:{v}"></span>'
            f"<code>--color-{k}</code><small>{v}</small></div>"
        )
    return "\n".join(cells)


def section(t: dict) -> str:
    n = t["name"]
    return f"""
<section class="theme-{n}" id="{n}">
  <header class="sec-head">
    <img src="{ASSETS[n]}" alt="{t['label_en']} mark" width="56" height="56">
    <div>
      <h2>{t['label_en']} <span class="zh">／ {t['label_zh']}</span></h2>
      <p class="mood">{t['mood']}</p>
    </div>
  </header>

  <h3>色彩 tokens</h3>
  <div class="swatches">{swatches(t)}</div>

  <h3>字體排印</h3>
  <div class="type-row">
    <div class="card type-display"><span class="tag">--font-display</span>
      <p class="display">Vault 安全無虞 Aa 123</p></div>
    <div class="card type-body"><span class="tag">--font-sans / body</span>
      <p>密碼庫條目已同步。The quick brown fox jumps over the lazy dog 0123456789。</p></div>
    <div class="card type-mono"><span class="tag">--font-mono</span>
      <p><code>edgar vault — v1.38.0 ✓</code></p></div>
  </div>

  <h3>圓角 × 陰影 × 按鈕 × 動態</h3>
  <div class="demo-row">
    <div class="card r-sm sh-sm"><span class="tag">radius-sm · shadow-sm</span></div>
    <div class="card r-md sh-md"><span class="tag">radius-md · shadow-md</span></div>
    <div class="card r-lg sh-lg"><span class="tag">radius-lg · shadow-lg</span></div>
    <button class="btn-primary">主要動作</button>
    <button class="btn-accent">強調</button>
    <button class="btn-pill">膠囊按鈕</button>
    <div class="lift-demo"><div class="dot"></div><span class="tag">hover 位移（--motion-lift）</span></div>
  </div>
</section>"""


def main() -> None:
    themes = [json.loads((TOKENS / f"{s}.json").read_text(encoding="utf-8")) for s in SECTIONS]
    css_blocks = "\n\n".join(theme_css_block(t) for t in themes)
    nav = "\n".join(
        f'<a href="#{t["name"]}" class="theme-{t["name"]} navlink">{t["label_en"]}</a>'
        for t in themes
    )
    body = "\n".join(section(t) for t in themes)

    html = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EDGAR Vault Design Tokens — 四主題預覽</title>
<style>
:root {{
  --page-bg: #17181c; --page-text: #f2f2f4; --page-muted: #9a9aa4;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0; background: var(--page-bg); color: var(--page-text);
  font-family: "Inter", "Segoe UI", system-ui, sans-serif; line-height: 1.6;
}}
.topbar {{
  position: sticky; top: 0; z-index: 10; display: flex; gap: 12px; align-items: center;
  padding: 12px 20px; background: rgba(23,24,28,0.92); backdrop-filter: blur(6px);
  border-bottom: 1px solid #2a2b31;
}}
.topbar h1 {{ font-size: 1rem; margin: 0 16px 0 0; }}
.navlink {{ padding: 4px 12px; border-radius: 999px; text-decoration: none; font-size: 0.85rem; }}
section {{ max-width: 1080px; margin: 0 auto; padding: 40px 20px 56px; }}
.sec-head {{ display: flex; gap: 16px; align-items: center; margin-bottom: 8px; }}
.sec-head img {{ border-radius: 12px; }}
h2 {{ margin: 0; font-size: 1.6rem; }}
.zh {{ color: var(--page-muted); font-weight: 400; }}
.mood {{ margin: 2px 0 0; color: var(--page-muted); }}
h3 {{ font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.08em;
     color: var(--page-muted); margin: 28px 0 10px; }}
.swatches {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }}
.swatch {{ background: var(--color-surface); border: 1px solid var(--color-border);
  border-radius: 10px; padding: 8px 10px; color: var(--color-text); font-size: 0.75rem; }}
.chip {{ display: block; height: 34px; border-radius: 6px; margin-bottom: 6px;
  border: 1px solid rgba(0,0,0,0.15); }}
.swatch small {{ color: var(--color-text-muted); display: block; }}
.type-row, .demo-row {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: stretch; }}
.card {{ background: var(--color-surface); color: var(--color-text);
  border: 1px solid var(--color-border); padding: 16px; flex: 1 1 220px; min-height: 90px; }}
.tag {{ display: block; font-size: 0.7rem; color: var(--color-text-muted);
  font-family: var(--font-mono); margin-bottom: 6px; }}
.display {{ font-family: var(--font-display); font-weight: var(--font-display-weight);
  letter-spacing: var(--font-display-letter-spacing); font-size: 1.6rem; margin: 0;
  color: var(--color-primary); }}
.type-body p {{ margin: 0; }}
.type-mono code {{ font-family: var(--font-mono); color: var(--color-accent); }}
.r-sm {{ border-radius: var(--radius-sm); box-shadow: var(--shadow-sm); }}
.r-md {{ border-radius: var(--radius-md); box-shadow: var(--shadow-md); }}
.r-lg {{ border-radius: var(--radius-lg); box-shadow: var(--shadow-lg); }}
button {{
  font-family: var(--font-sans); font-size: 0.95rem; cursor: pointer;
  border: none; padding: 12px 22px;
  transition: transform var(--motion-duration-base) var(--motion-ease-standard),
              box-shadow var(--motion-duration-base) var(--motion-ease-standard);
}}
button:hover {{ transform: var(--motion-lift); }}
button:focus-visible {{ outline: none; box-shadow: var(--shadow-glow), 0 0 0 3px var(--color-focus-ring); }}
.btn-primary {{ background: var(--color-primary); color: var(--color-primary-contrast);
  border-radius: var(--radius-md); box-shadow: var(--shadow-md); }}
.btn-accent {{ background: var(--color-accent); color: var(--color-primary-contrast);
  border-radius: var(--radius-md); }}
.btn-pill {{ background: var(--color-surface-2); color: var(--color-primary);
  border-radius: var(--radius-pill); border: 1px solid var(--color-border); }}
.lift-demo {{ flex: 0 0 140px; display: grid; place-items: center; gap: 6px;
  background: var(--color-surface-2); border-radius: var(--radius-md); padding: 10px; }}
.dot {{ width: 34px; height: 34px; border-radius: 50%; background: var(--color-primary);
  transition: transform var(--motion-duration-slow) var(--motion-ease-spring); }}
.lift-demo:hover .dot {{ transform: var(--motion-lift) rotate(12deg); }}
@media (prefers-reduced-motion: reduce) {{
  button, .dot {{ transition: none; }}
  button:hover, .lift-demo:hover .dot {{ transform: none; }}
}}
footer {{ max-width: 1080px; margin: 0 auto; padding: 0 20px 48px;
  color: var(--page-muted); font-size: 0.8rem; }}
</style>
<style>
/* ===== theme token blocks (generated from tokens/*.json) ===== */
{css_blocks}
</style>
</head>
<body>
<nav class="topbar">
  <h1>EDGAR Vault Design Tokens</h1>
  {nav}
  <span style="margin-left:auto;font-size:0.75rem;color:var(--page-muted)">離線預覽 · 無外部請求 · CC0-1.0</span>
</nav>
{body}
<footer>
  全部樣式由 tokens/*.json 產生（tools/build_preview.py）；無障礙量測見 spec.md。
  預設字體皆為系統字體堆疊，離線可完整顯示。互動示範：hover 卡片與按鈕、Tab 聚焦按鈕。
</footer>
</body>
</html>
"""
    (ROOT / "preview.html").write_text(html, encoding="utf-8")
    print("wrote", ROOT / "preview.html")


if __name__ == "__main__":
    main()
