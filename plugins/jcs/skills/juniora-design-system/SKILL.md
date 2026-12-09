---
name: juniora-design-system
description: >
  Juniora's J-Kit design system for anything visual the pipeline makes (web
  previews, SVGs, image briefs): colour tokens (primitive + semantic with
  light/dark), DanaFaNum/Nunito typography scale, spacing/radius/heights,
  the 360×772 mobile breakpoint, raised two-layer buttons, track characters
  and Hoosha, and the generated
  tokens.css. Use when choosing colours, fonts or sizes, styling a web
  preview, drawing an SVG, or when J-Kit changes in Figma.
---

# J-Kit design system

Source of truth: Figma «🔷 J-Kit» (`uHlbUN4rei1NwpaOiH2iTK`), read 2026-11-29 into
`knowledge/design-system/tokens.json`. Lesson UI: Figma «🧑‍🎓 Courses» (`pefoVgbsgPOQdMDgq2GKxB`).
The site snapshot supplements Figma with deployed CSS tokens and component details.
See `knowledge/design-system/lesson-page.md` for the lesson renderer. On conflicts,
retain Figma values for the shared preview tokens.
`knowledge/design-system/tokens.css` is GENERATED from tokens.json
(`python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" design css`); never edit it by hand.

## Use semantic tokens
| need | token | light |
|---|---|---|
| page / card background | `--jk-bg-main` / `--jk-bg-variant` | `#f7f7f7` / `#ffffff` |
| text strong / default / soft | `--jk-fg-strong` / `--jk-fg-default` / `--jk-fg-soft` | `#131313` / `#333333` / `#646464` |
| primary button | `--jk-btn-primary-bg`, `-fg`, `-border` | `#a0e747`, `#333333`, `#48a700` |
| right / wrong | `--jk-bg-success` + green-700 / `--jk-bg-destructive` + red-700 | |
| link | `--jk-link-secondary` | `#27a0e4` |
| divider | `--jk-divider-main` | `#e3e3e3` |
Dark mode values are in tokens.css under `prefers-color-scheme: dark`.

Never: green `#a0e747` as text on a light background (low contrast; use green-800/900);
white text on the green button; colours outside tokens.json.

## Type
Persian `DanaFaNum` (Dana with Persian digits), English `Nunito`, code `Consolas`
(site stack with `Courier Prime`, `Courier New` and monospace fallbacks).
Scale (size/line-height): h5 24/40, h6 20/36,
subtitle 16/32 bold, body 16/36 and 14/32, caption 12/28, buttons 16/32 or 14/28.
On a phone use h6 at most for titles inside a web preview. Classes `.jk-h1…h6`,
`.jk-body-regular-lg`, … exist in tokens.css.

## Layout
Spacing 2, 4, 6, 8, 12, 16, 20, 24, 32, 48… (`--jk-space-01…16`); radius 8/12/16/20/22 and
pill (`--jk-radius-xsm…xlg`, `-rounded`); control heights 24/32/40/48/56. Mobile 360×772,
desktop 1440×1024; modals full width on mobile.

Use `.jk-btn` with `.jk-btn-sm`, `.jk-btn-md`, `.jk-btn-lg` or `.jk-btn-xl`
(heights 32/38/46/54 px and radii 12/16/20/22 px). The front sits 2 px above the
back at rest and meets it on press. The default is primary. Add `.jk-btn-neutral`
for a neutral action. The preview kit also applies these styles to its existing buttons.

## Characters
`knowledge/characters.yaml`: one character per track (CodeBot, Blocky, Python, JB, Web, Inko
for product design, Finance, the hack hooded figure), narrator Hoosha, and the logo lockups.
Style: flat dark `#333333` silhouette with white details on a stepped J-Kit green background.
The files are bundled in `${CLAUDE_PLUGIN_ROOT}/assets/` (brand, characters, illustrations,
lottie; see its README.md). Hoosha is in `assets/characters/hoosha.svg`.

## When J-Kit changes
The Figma MCP quota on our View seat is tiny. Re-read only the changed nodes (ids in
`tokens.json` → `source.nodes`), update tokens.json, run `design css`, run the tests, commit.
