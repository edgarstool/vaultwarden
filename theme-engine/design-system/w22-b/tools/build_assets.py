#!/usr/bin/env python3
"""W22-B PNG asset generator (reproducible, original artwork).

Draws the 512x512 PNG sibling of each theme's SVG mark using Pillow.
Run:  python3 tools/build_assets.py
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
S = 512
CX = CY = S / 2


def canvas():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def hex2rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def sparkle():
    img, d = canvas()

    def star(cx, cy, r, long_r, color, rot=0.0):
        pts = []
        for i in range(8):
            ang = rot + i * math.pi / 4
            rad = long_r if i % 2 == 0 else r
            pts.append((cx + rad * math.sin(ang), cy - rad * math.cos(ang)))
        d.polygon(pts, fill=color)

    # layered four-point sparkles (outer soft pink, inner violet) + accents
    star(CX, CY, 64, 236, hex2rgba("#D973A6"))
    star(CX, CY, 40, 196, hex2rgba("#8E5BD9"))
    d.ellipse([CX - 46, CY - 46, CX + 46, CY + 46], fill=hex2rgba("#FFF5FA"))
    star(408, 388, 40, 128, hex2rgba("#C2417E"))
    star(120, 412, 32, 100, hex2rgba("#B98AE0"))
    star(428, 128, 22, 68, hex2rgba("#E38BB4"))
    return img


def neon():
    img, d = canvas()
    d.rounded_rectangle([8, 8, S - 8, S - 8], radius=56, fill=hex2rgba("#0B0E1A"))
    # glow
    for r, a in ((150, 40), (120, 70), (90, 110)):
        d.ellipse([CX - r, CY - r - 16, CX + r, CY + r - 16], fill=hex2rgba("#33E1FF", a))
    # star ring (octagram outline)
    pts = []
    for i in range(16):
        ang = -math.pi / 2 + i * math.pi / 8
        rad = 150 if i % 2 == 0 else 62
        pts.append((CX + rad * math.cos(ang), CY - 16 + rad * math.sin(ang)))
    for w, col in ((22, hex2rgba("#33E1FF")), (10, hex2rgba("#FF4FD8"))):
        d.line(pts + [pts[0]], fill=col, width=w, joint="curve")
    d.ellipse([CX - 22, CY - 38, CX + 22, CY + 6], fill=hex2rgba("#FF4FD8"))
    d.ellipse([400, 100, 436, 136], fill=hex2rgba("#33E1FF"))
    d.ellipse([92, 372, 116, 396], fill=hex2rgba("#FF4FD8"))
    d.ellipse([416, 344, 434, 362], fill=hex2rgba("#93A0CB"))
    return img


def snowflake():
    img, d = canvas()
    col = hex2rgba("#4A8CBF")
    L = 212          # spoke length from center
    for k in range(6):
        a = math.radians(k * 60 - 90)
        ux, uy = math.cos(a), math.sin(a)
        d.line([(CX, CY), (CX + L * ux, CY + L * uy)], fill=col, width=20)
        # two branch pairs, angled ±30° off the spoke
        for frac in (0.55, 0.9):
            bx, by = CX + L * frac * ux, CY + L * frac * uy
            for sign in (-1, 1):
                b = math.radians(30) * sign
                ca, sa = math.cos(b), math.sin(b)
                ex = bx + 66 * (ux * ca - uy * sa)
                ey = by + 66 * (ux * sa + uy * ca)
                d.line([(bx, by), (ex, ey)], fill=col, width=14)
    d.ellipse([CX - 34, CY - 34, CX + 34, CY + 34], fill=hex2rgba("#FFFFFF"), outline=col, width=14)
    return img


def leaf():
    img, d = canvas()
    pts = []
    # leaf silhouette: two mirrored quadratic-ish arcs
    for i in range(33):
        t = i / 32
        y = 40 + t * 432
        w = 210 * math.sin(math.pi * min(t * 1.15, 1.0)) ** 0.9 * (1 - 0.25 * t)
        pts.append((CX - w, y))
    for i in range(32, -1, -1):
        t = i / 32
        y = 40 + t * 432
        w = 210 * math.sin(math.pi * min(t * 1.15, 1.0)) ** 0.9 * (1 - 0.25 * t)
        pts.append((CX + w, y))
    d.polygon(pts, fill=hex2rgba("#3F6D33"))
    # midrib stops at the leaf edge; veins angle upward toward the tip
    d.line([(CX, 48), (CX, S - 48)], fill=hex2rgba("#E8EFE2"), width=12)
    for y in (150, 230, 310):
        ln = 150 - abs(y - 230) * 0.35
        d.line([(CX, y), (CX - ln, y - 40)], fill=hex2rgba("#E8EFE2"), width=9)
        d.line([(CX, y), (CX + ln, y - 40)], fill=hex2rgba("#E8EFE2"), width=9)
    # highlight + copper dewdrop, kept inside the leaf silhouette
    d.ellipse([186, 120, 236, 200], fill=hex2rgba("#F4F7F0", 170))
    d.ellipse([330, 384, 382, 436], fill=hex2rgba("#8F5527"))
    return img


BUILDERS = {
    "girl-magic/sparkle-mark": sparkle,
    "star-neon/neon-constellation": neon,
    "winter-tale/frost-snowflake": snowflake,
    "forest-sprite/leaf-sprite": leaf,
}

if __name__ == "__main__":
    for name, fn in BUILDERS.items():
        out = ASSETS / f"{name}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        fn().save(out)
        print("wrote", out)
