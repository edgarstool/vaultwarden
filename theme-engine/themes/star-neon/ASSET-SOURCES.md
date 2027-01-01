# Asset Sources - Star Neon (星際霓虹)

Runtime assets are inlined as data URIs by the theme engine at activation
time; nothing external is loaded (no external scripts, fonts or images).
No Edgar's Universe mascots are used in this theme.

## Artwork

- `assets/neon-constellation.svg` / `assets/neon-constellation.png` - W22-B
  "star-neon" mark (deep-space neon constellation), original work,
  **CC0-1.0**, from `design-system/w22-b/assets/star-neon/`. The SVG is used
  for `$logo-default` / `$logo-admin` and the admin brand image (referenced
  with the explicit `.svg` filename so the SVG is selected even though a
  same-stem PNG sits next to it).

## Tokens

`tokens.json` carries the W22-B "star-neon" token set (CC0-1.0, from
`design-system/w22-b/tokens/star-neon.json`) plus a top-level `theme-marker`
string and derived tokens. WCAG 2.1 AA contrast measurements remain in the
design-system source of truth:
`design-system/w22-b/tokens/star-neon.json` (`accessibility.measured`);
they are not duplicated into the runtime package because the engine accepts
only string scalars and the `tokens` object at the top level.

## Derived-token conventions

- `color.<name>-rgb` - space-separated `R G B` tuple derived from the W22-B
  hex `color.<name>` (e.g. `color.text-rgb` = `232 237 255` for `#E8EDFF`).
  Web Vault semantic variables (`--color-text-main`, `--color-text-muted`,
  `--color-text-contrast`) expect RGB tuples, not hex.
- Dark-mode derivatives: **this theme is dark by default** (W22-B deep-space
  palette), so every `-dark` alias maps **1:1** to its W22-B color
  (`bg-dark` = `bg`, `surface-dark` = `surface`, `text-dark` = `text`, ...)
  and each has an `-rgb` tuple sibling. The theme therefore stays dark in
  every mode; no separate palette is invented and contrast is exactly the
  W22-B measured AA ratios.
