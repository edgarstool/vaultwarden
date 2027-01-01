# Asset Sources - Magical Girl (少女魔法)

Runtime assets are inlined as data URIs by the theme engine at activation
time; nothing external is loaded (no external scripts, fonts or images).

## Artwork

- `assets/sparkle-mark.svg` / `assets/sparkle-mark.png` - W22-B "girl-magic"
  mark (four-point sparkle), original work, **CC0-1.0**, from
  `design-system/w22-b/assets/girl-magic/`. The SVG is used for
  `$logo-default` / `$logo-admin` and the admin brand image (referenced with
  the explicit `.svg` filename so the SVG is selected even though a
  same-stem PNG sits next to it).
- `assets/edgar-data-cat.png` / `assets/edgar-star-guardian.png` - reused
  from Edgar's Universe **Hermes Pets** avatar pack. Decorative mascots for
  **this theme only** (`pointer-events: none`, hidden on small screens).
- `assets/edgar-vault-mark.svg` - legacy engine-authored placeholder mark,
  kept for historical reference only; **unused** since the W22-B integration.

## Tokens

`tokens.json` carries the W22-B "girl-magic" token set (CC0-1.0, from
`design-system/w22-b/tokens/girl-magic.json`) plus a top-level
`theme-marker` string and derived tokens. WCAG 2.1 AA contrast measurements
remain in the design-system source of truth:
`design-system/w22-b/tokens/girl-magic.json` (`accessibility.measured`);
they are not duplicated into the runtime package because the engine accepts
only string scalars and the `tokens` object at the top level.

## Derived-token conventions

- `color.<name>-rgb` - space-separated `R G B` tuple derived from the W22-B
  hex `color.<name>` (e.g. `color.text-rgb` = `74 33 64` for `#4A2140`).
  Web Vault semantic variables (`--color-text-main`, `--color-text-muted`,
  `--color-text-contrast`) expect RGB tuples, not hex.
- Dark-mode derivatives (this is a light theme) - channel-wise mixes of
  W22-B colors only, no separate palette is invented:
  - `bg-dark` = 88% `text` + 12% `bg`
  - `surface-dark` = 85% `text` + 15% `surface`
  - `surface-2-dark` = 80% `text` + 20% `surface-2`
  - `text-dark` = 90% `bg` + 10% `text`
  - `text-muted-dark` = 55% `bg` + 45% `text-muted`
  - `border-dark` = 60% `text-muted` + 40% `bg-dark`
  - every dark token also has an `-rgb` tuple sibling (e.g. `text-dark-rgb`)
- Resulting dark pairs keep readable contrast (e.g. `text-dark` `#EDE0E7`
  on `bg-dark` `#603A56` is well above WCAG AA 4.5:1).
