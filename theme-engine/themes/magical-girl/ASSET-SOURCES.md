# Asset Sources - Magical Girl DARK SOFT (少女魔法・暗色柔和) v1.1.0

**This package is the default dark, soft, low-glare variant.** The base
palette in `tokens.json` is already dark, so `:root` renders dark regardless
of OS light mode, and `prefers-color-scheme: dark` / `body.theme_dark` remain
dark and readable (the `-dark` aliases map 1:1 to the base palette - dark mode
never switches back to bright surfaces).

**Bright baseline:** the preserved bright W22-B rendering lives in
`themes/magical-girl-bright` (v1.0.0, id `magical-girl-bright`) as the
comparison / rollback reference for this dark-soft default.

Runtime assets are inlined as data URIs by the theme engine at activation
time; nothing external is loaded (no external scripts, fonts or images).

## Artwork (unchanged from the W22-B integration)

- `assets/sparkle-mark.svg` / `assets/sparkle-mark.png` - W22-B "girl-magic"
  mark (four-point sparkle), original work, **CC0-1.0**, from
  `design-system/w22-b/assets/girl-magic/`. Used for `$logo-default` /
  `$logo-admin` and the admin brand image (explicit `.svg` filename so the
  SVG is selected even though a same-stem PNG sits next to it).
- `assets/edgar-data-cat.png` / `assets/edgar-star-guardian.png` - reused
  from Edgar's Universe **Hermes Pets** avatar pack. Decorative mascots for
  **this theme only** (`pointer-events: none`, hidden on small screens).
- `assets/edgar-vault-mark.svg` - legacy engine-authored placeholder mark,
  kept for historical reference only; **unused**.

## Tokens

`tokens.json` keeps the W22-B "girl-magic" token structure and keys
(CC0-1.0) with a **dark plum/rose low-glare adaptation** of the color and
shadow groups, plus the top-level `theme-marker` string `magical-girl-1.1.0`.
Font, radius and motion groups are unchanged from W22-B. WCAG measurements
for the original bright W22-B set remain in the design-system source of
truth: `design-system/w22-b/tokens/girl-magic.json`
(`accessibility.measured`).

## Final palette (v1.1.0 dark soft)

| Token | Value | Notes |
| --- | --- | --- |
| `color.bg` | `#17121D` | relative luminance ~0.007 (very dark plum) |
| `color.surface` | `#211A29` | luminance ~0.012 |
| `color.surface-2` | `#2A2233` | raised surface |
| `color.text` | `#F3E6EE` | luminance ~0.82; ~15:1 on bg, ~14:1 on surface (AAA) |
| `color.text-muted` | `#C3A9BA` | ~8.5:1 on bg, ~7.8:1 on surface (AA) |
| `color.primary` | `#B85C86` | rose; ~4.3:1 as text on bg and as button bg with `#FFFFFF` label (passes AA large-text/UI 3:1; marginally below 4.5:1 for normal-size text - see note below) |
| `color.primary-contrast` | `#FFFFFF` | button label on primary |
| `color.accent` | `#8A6FB0` | soft purple accent / hover |
| `color.success` | `#7FC8A9` | soft mint |
| `color.warning` | `#D8B86A` | muted gold |
| `color.danger` | `#E08A9B` | soft rose-red |
| `color.border` | `#4A3650` | decorative plum border |
| `color.focus-ring` | `#C99BDB` | light plum focus ring (3px, per W22-B rule) |

Shadows are low-glare by design: `shadow.sm/md/lg` are black at 0.30/0.35/0.40
alpha with tight blur radii, and `shadow.glow` is a subtle 3px focus ring at
`rgba(201, 155, 219, 0.22)` - no bright white glow and no neon bloom.

**Contrast note:** body text pairs are AAA/AA (14-15:1 and 7.8-8.5:1). The
`primary` pairs measure ~4.3:1 in both directions (primary as text on bg;
white label on primary button), which passes WCAG AA for large text and UI
components (3:1) but is marginally below 4.5:1 for normal-size text. If
strict 4.5:1 normal-text contrast is required for primary-colored text or
button labels, use the preserved bright baseline
(`themes/magical-girl-bright`, whose W22-B pairs measure >= 4.5:1) or darken
`color.primary` one step.

## Derived-token conventions

- `color.<name>-rgb` - space-separated `R G B` tuple recomputed from the dark
  hex `color.<name>` (e.g. `color.text-rgb` = `243 230 238` for `#F3E6EE`).
  Web Vault semantic variables (`--color-text-main`, `--color-text-muted`,
  `--color-text-contrast`) expect RGB tuples, not hex.
- `-dark` aliases - because the base palette is already dark, every `-dark`
  token maps **1:1** to its base color (e.g. `bg-dark` = `bg` = `#17121D`),
  each with an `-rgb` tuple sibling. This guarantees
  `prefers-color-scheme: dark` and `body.theme_dark` stay dark and readable
  and never fall back to bright surfaces. No separate palette is invented.
