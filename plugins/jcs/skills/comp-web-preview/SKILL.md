---
name: comp-web-preview
description: >
  Build Juniora web previews (وب‌پریوی, %web_preview_<slug>%): small
  self-contained HTML activities shown in a lesson frame with «بزرگ‌نمایی»
  and «دانلود کد» buttons. Covers the template kit (17 templates: tap,
  match, flashcards, fake-phone, pin-lock, popup-sim, prompt, code-run,
  robot, scenario…), the JSON spec, `jcs wp build`, J-Kit tokens and fonts,
  the inline-first layout rule, audio only from buttons, measuring with
  `jcs wp measure`, and the manual panel step (no MCP tool yet). Use for any
  web preview work or when test reports T-005.
---

# Web previews

`CLI` = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`. Kit: `${CLAUDE_PLUGIN_ROOT}/web-preview-kit/`
(`templates/*.html`, `base.css`, `base.js`, `narrator.svg`), ported from the english in
technology course.

## 1. How it shows on the site (Figma «Courses», node 8515:17903)
A white card with the page in an iframe and a bottom bar: «بزرگ‌نمایی» (neutral) and
«دانلود کد» (primary green). In the lesson column the frame is wide and short; the iframe
height is set per preview in the admin panel (use the height `wp measure` suggests).
Maximize opens it full screen (360×772 on a phone).

**Inline-first rule:** the activity must work completely in the inline frame without
scrolling sideways: one title line (h6 size), one main interaction, one button. Full
screen may add room, never required steps. «دانلود کد» means kids read the source: keep
the HTML tidy, commented, no minified libraries.

## 2. Build
1. Pick a template (read its `<script>` to see which `DATA` keys it expects; the english
   course specs under `english in technology/content/ch*/` are working examples).
2. Write `web-previews/_specs/<slug>.json`:
   ```json
   {"template": "pin-lock", "name": "hk-c01-pin", "title": "قفل ۴ رقمی",
    "data": {"intro": "سلام! من هوشام. رمز رو حدس بزن.", "...": "..."}}
   ```
   `name` = the component slug. Text in DATA is Persian, spoken style (skill `persian-style`).
3. `CLI wp build web-previews/_specs/<slug>.json --path <ws>` → `web-previews/<slug>/index.html`
   + `<slug>.zip`. tokens.css (J-Kit) and base.css are injected; no external fonts or CDNs.
4. Audio: objects with `"say"` get TTS audio when `edge-tts` is installed; otherwise the
   page is built silent with a warning. Audio plays only from the speaker button (R23).
5. New template? Copy the closest one, keep the `/*__BASE_CSS__*/`, `/*__BASE_JS__*/` and
   `__TITLE__` markers, use `var(--jk-…)` colours only.

## 3. Check
- `CLI test --path <ws>` (T-005): single file, no external `src`/`href`, viewport meta,
  ≤ 300 KB, no autoplay audio.
- `CLI wp measure --path <ws>` (needs `pip install playwright`; uses Edge if present):
  height at inline-desktop 580 px, inline-mobile 330 px and full-mobile 360×772, and
  horizontal overflow. Overflow is an error; enter the suggested iframe height in the panel.
- Colours: J-Kit tokens only (`--jk-*` or the legacy short names in base.css). Some
  templates still contain a few fixed colours (code-editor syntax, fake app screens); do
  not add more.
- Narrator is Hoosha; `narrator.svg` is the bot used so far. When the Hoosha SVG is exported
  from Figma (node 13760:50) replace that file. On a product-design course Inko may appear
  as the track's guest (`assets/characters/inko/`, pick the mood). Celebrations and waiting
  states can use the site's own animations in `assets/lottie/`; the Juniora logo only from
  `assets/brand/`.

## 4. Publish (manual until mcp-gaps #3 is fixed)
The component YAML is `{type: web_preview, slug, title, path: web-previews/<slug>/index.html}`.
At sync, `manual-steps.md` lists: create Web Preview `<slug>` in the admin panel, upload
`web-previews/<slug>.zip`, set the iframe height. The guard blocks subsections that embed
`%web_preview_<slug>%` until the slug is in the ledger.
