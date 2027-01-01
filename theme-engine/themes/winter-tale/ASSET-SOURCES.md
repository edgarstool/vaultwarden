# Asset Sources - Winter Tale (冬季童話)

Runtime assets are inlined as data URIs by the theme engine at activation
time; nothing external is loaded (no external scripts, fonts or images).
No Edgar's Universe mascots are used in this theme.

## Artwork

- `assets/frost-snowflake.svg` / `assets/frost-snowflake.png` - W22-B
  "winter-tale" mark (six-arm frost snowflake), original work, **CC0-1.0**,
  from `design-system/w22-b/assets/winter-tale/`. The SVG is used for
  `$logo-default` / `$logo-admin` and the admin brand image (referenced with
  the explicit `.svg` filename so the SVG is selected even though a
  same-stem PNG sits next to it).

## Tokens

`tokens.json` carries the W22-B "winter-tale" token set (CC0-1.0, from
`design-system/w22-b/tokens/winter-tale.json`) plus a top-level
`theme-marker` string and derived tokens. WCAG 2.1 AA contrast measurements
remain in the design-system source of truth:
`design-system/w22-b/tokens/winter-tale.json` (`accessibility.measured`);
they are not duplicated into the runtime package because the engine accepts
only string scalars and the `tokens` object at the top level.

## Derived-token conventions

- `color.<name>-rgb` - space-separated `R G B` tuple derived from the W22-B
  hex `color.<name>` (e.g. `color.text-rgb` = `30 58 85` for `#1E3A55`).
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
- Resulting dark pairs keep readable contrast (e.g. `text-dark` `#DDE4EA`
  on `bg-dark` `#375169` is well above WCAG AA 4.5:1).
