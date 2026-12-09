# Juniora assets (bundled with the plugin)

Real Juniora brand files, so every machine that installs `jcs` has them. Originals live in
`Desktop/Juniora assets/` (characters, illustrations, Lottie) and in the logo set of the old
`juniora-skill` repo (brand/). Agents reference them as `${CLAUDE_PLUGIN_ROOT}/assets/...`;
a course copies what it uses into its own `assets/` before upload (J-Box, manual step).

Which character belongs to which track, and which logo lockup to use: `knowledge/characters.yaml`.

| folder | what | use |
|---|---|---|
| `brand/` | logo: green cloud on a staircase. `logo-en-*` (juniora), `logo-fa-*` (جونیورا), `logo-fa-en-*` (both); `-green` `#a0e747` and `-dark` `#303030`, transparent PNG 2250²; `logo-en-green-on-dark.jpg` 1920×1080 | covers, end-of-course card, web-preview header. Never redraw or recolour the logo. |
| `brand/*.svg` | dark vector lockups for English and Persian, Juniora mark, and Codecamp, Codebattle and Gym marks | keep the source colors |
| `characters/` | track characters as 194×136 cards (on the stepped green background): codebot, blocky, python, jb, web and finance in light/dark, hacker (PNG), and the In The Making placeholder | guest on its own track; reference image for image-model briefs |
| `characters/hoosha.svg` | Hoosha from the local Figma export | narrator in web previews and lesson asides |
| `characters/inko/` | Inko, product-design character: 8 moods (happy, pleased, excited, determined, thinking, surprised, sad, sleepy) + front/¾/back views, each light and dark; `inko-all-poses-preview.png` | free-standing figure; pick the mood that matches the moment |
| `illustrations/` | site illustrations (landing 1-3, login 1-2, road, track), SVG | style reference for briefs; not for lessons as-is (some are 150-520 KB) |
| `lottie/` | dotLottie animations from the site: ai-program (congrats, hello, waiting, writing, notebook, phone), landing, learning-paths, codebattle | celebration / waiting moments in web previews (`<dotlottie-player>`) |

Not bundled (too big or not for lessons): the logo-motion MP4s, `motion/Hero_Section.gif` (21 MB),
JPG duplicates of the illustrations, the Inko character-sheet HTML.

Figma reference exports for the lessons and icon catalogue live in `docs/figma-reference/`.
The export log in `docs/figma-export-list.fa.md` records sources and open items.
