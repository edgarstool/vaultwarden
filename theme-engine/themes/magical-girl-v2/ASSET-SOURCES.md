# Asset Sources — 月隙守護 (Moon-Gap Guardian) · Design System v2 · theme 2.0.0

**Theme id:** `magical-girl-v2` · **marker:** `magical-girl-v2-2.0.0` · **pins:**
Vaultwarden `=1.38.0`, web vault `=2026.11.5`.

**This package is dark by design.** The base palette in `tokens.json` is already
dark, so `:root` renders dark regardless of OS light mode, and
`prefers-color-scheme: dark` / `body.theme_dark` / `body.theme_light` all
re-assert the same dark values (the `-dark` aliases map 1:1 to the base
palette — the in-app light toggle can never produce a half-bright UI). No
separate bright palette is invented; the v1 bright baseline remains in
`themes/magical-girl-bright` for comparison/rollback reference only.

**Design direction 「月隙守護」:** mature, quiet, trustworthy magical-tech.
Dark plum canvas, dusty rose primary, lavender/cream/mint accents used
sparingly, sparse celestial details, original moon-fox guardian. Magic comes
from moon phases, star points and material — not from saturated color,
neon, glassmorphism or decoration overload. This is a rebuild of hierarchy,
typography, spacing, density and component states, not a recolor of
`magical-girl` v1.

Runtime assets are inlined as data URIs by the theme engine at activation
time; nothing external is loaded (no external scripts, fonts or images).
Font stacks are system fonts only (Noto Sans/Serif CJK TC first).

## Artwork (original EDGAR Vault work, CC0-1.0)

All four assets are original works authored for EDGAR Vault Design System v2
and copied from `design-system/v2/assets/` (the source of truth). The copies
in `themes/magical-girl-v2/assets/` are what the engine inlines.

| Asset | Use | Notes |
| --- | --- | --- |
| `assets/edgar-vault-mark.svg` | Web-vault nav logo (`bit-nav-logo`), login logo image, admin navbar brand | Shield + crescent moon + keyhole mark, 64×64 viewBox, 1.2 KB |
| `assets/edgar-vault-wordmark.svg` | Login/landing header (`auth-anon-layout bit-landing-header`) | Mark + EDGAR VAULT wordmark, 360×72 viewBox, 1.2 KB |
| `assets/constellation.svg` | Decorative star-field wash on the anon layout (SCSS) and admin body background | Sparse four-point stars, strokes already at 0.18–0.22 opacity, 512×512, 0.7 KB |
| `assets/lumi-guardian.webp` | Decorative moon-fox guardian on the anon layout (login/unlock/register) | 153 KB WebP derivative of the 2.26 MB PNG source → ~204 KB base64. Inlined **exactly once** via the `--edgar-asset-guardian` custom property. Decorative only: `pointer-events: none`, hidden at ≤768px. Deliberately **not** inlined into `admin.base.hbs`; the admin uses the mark + constellation instead. |

All artwork is decorative: it never blocks functional controls
(`pointer-events: none` / background layers), is hidden on small screens,
and is disabled under `prefers-reduced-motion` together with all other
transitions.

## Tokens

`tokens.json` mirrors **`design-system/v2/tokens.json` (source of truth)**
under a top-level `tokens` object (the engine's nested schema, recursively
flattened to dot keys such as `color.primary` / `font.size.xs`).
Top-level scalar metadata (`name`, `version`, `theme_marker`, `concept`) is
kept verbatim, plus `theme-marker` = `magical-girl-v2-2.0.0`.

Engine constraint: every leaf value must be a **string**, so numeric source
values are stringified without change (`font.weight.regular` 400 → `"400"`,
`font.line_height.tight` 1.25 → `"1.25"`).

### Derived-token conventions

- `color.<name>-rgb` — space-separated `R G B` tuple recomputed from the hex
  `color.<name>` (e.g. `color.text-rgb` = `244 237 242` for `#F4EDF2`).
  Web-vault semantic variables (`--color-text-main`, `--color-text-muted`,
  `--color-text-contrast`) expect RGB tuples, not hex; background/border
  semantic variables take hex.
- `color.<name>-dark` / `color.<name>-dark-rgb` — because the base palette is
  already dark, every `-dark` token maps **1:1** to its base color. Used by
  the dark-mode re-assert blocks in the SCSS and admin template.
- `color.<name>-soft` — precomputed sRGB mix of 14% `color.<name>` over
  `color.surface` (`#1C181F`); used for selected/active pill backgrounds and
  alert surfaces.
- `color.<name>-soft-border` — precomputed sRGB mix of 35% `color.<name>`
  over `color.border` (`#3C3342`); used for soft borders.
- Soft mixes exist for `primary`, `lavender`, `cream`, `mint`, `success`,
  `warning`, `danger`. They are precomputed (not `color-mix()`) so the Rust
  SCSS compiler (`sasso-core`) never has to parse modern CSS color
  functions; the admin `<style>` block (plain CSS, not SCSS-compiled) may
  still use `color-mix()` for its low-glare alert overrides, as v1 did.

## Final palette (v2.0.0) with measured contrast

| Token | Value | Contrast notes (WCAG) |
| --- | --- | --- |
| `color.bg` | `#141117` | dark plum canvas |
| `color.surface` | `#1C181F` | cards / rails |
| `color.surface-raised` | `#242029` | menus, headers |
| `color.surface-hover` | `#2B2531` | hover fills |
| `color.text` | `#F4EDF2` | 16.3:1 on bg, 15.2:1 on surface (AAA) |
| `color.text-secondary` | `#C8BBCB` | 10.2:1 on bg, 9.5:1 on surface (AAA) |
| `color.text-muted` | `#9B8EA2` | 6.1:1 on bg, 5.7:1 on surface (AA) |
| `color.border` | `#3C3342` | hairline borders |
| `color.border-strong` | `#74617E` | input borders |
| `color.primary` | `#D7A3C2` | dusty rose; 8.8:1 as text on bg |
| `color.primary-hover` | `#E5B7D3` | hover fill |
| `color.primary-ink` | `#2A1624` | label on primary: 8.0:1 (AAA) |
| `color.lavender` | `#B8A6D9` | 7.2:1 on surface-raised |
| `color.cream` | `#F1D9A7` | 11.6:1 on surface-raised |
| `color.mint` | `#9FD8C0` | 9.9:1 on surface-raised |
| `color.success` | `#92CDAE` | 7.2:1 on success-soft |
| `color.warning` | `#E5C07B` | 7.5:1 on warning-soft |
| `color.danger` | `#E89AA8` | 6.2:1 on danger-soft |
| `color.focus` | `#D9C2F2` | focus ring; 11.5:1 on bg |
| `color.overlay` | `rgba(9, 7, 11, 0.72)` | dialog/lock scrim |

All body/text pairs are AAA or AA; the primary button pair
(`primary-ink` on `primary`) measures 8.0:1 — a strict improvement over the
v1 rose pair (~4.3:1).

## Selector strategy (SCSS entrypoint)

1. **Native semantic web-vault variables** (`--color-bg-*`, `--color-text-*`,
   `--color-border-*`) — the primary theming API; rows, cards, dialogs,
   menus, empty/loading states and status text inherit from these.
2. **Stable component selectors** confirmed against web vault 2026.11.5: `app-root`, `app-login`, `app-lock`, `auth-anon-layout`, `auth-input-password`, `bit-landing-header`, `bit-nav-logo`, `tr[appvaultcipherrow]`, `app-vault-icon`, `app-vault-filter`, `bit-dialog`, `bit-form-control`, `bit-form-field`, `bit-section`, `button[buttontype]`, `a[routerlink="/signup"]`. The vault list is a native table in this build; `bit-item` is not present.
3. **Best-effort additive hooks** (ARIA role and class-substring selectors)
   that only recolor text/surfaces, never restructure layout.

The user stylesheet is included **last** in the compiled `vaultwarden.css`,
so these rules win specificity ties. No generic `button` selector is used —
only `button[buttontype="primary"]` / `button[bitbuttontype="primary"]` /
`button[type="submit"]` / `input[type="submit"]` are styled, so icon controls
keep their upstream metrics. Text inputs exclude
checkbox/radio/range/file/color/submit/button/hidden types. No core, API or
auth behavior is changed; no functional control is hidden.

## Admin template

`admin.base.hbs` is a full override of the native
`src/static/templates/admin/base.hbs` (pinned to Vaultwarden 1.38.0; higher
coupling than the SCSS entrypoint — re-sync on upstream version bumps). All
functional markup is preserved verbatim: meta tags, stylesheet/script links,
the SVG symbol defs, the navbar structure with all IDs/classes/hrefs/
`data-*` attributes, the theme switcher (`#bd-theme`, `#bd-theme-text`,
`data-bs-theme-value`, `[data-theme-icon-use]` — required by
`vw_static/admin.js`), the `{{#if logged_in}}` blocks, the
`{{> (lookup this "page_content") }}` partial and the bottom
`bootstrap.bundle.js` script. Visible labels are localized to Traditional
Chinese; `admin.js` only reads element text for the aria-label, so this is
safe. The skin restyles navbar, buttons, cards, forms, tables, alerts
(low-glare `color-mix` overrides so the plaintext `ADMIN_TOKEN` warning reads
as dark amber, never neon), badges, dropdowns, modals and pagination.
