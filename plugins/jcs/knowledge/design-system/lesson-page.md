# Juniora lesson rendering

The deployed stylesheet captured on 2026-12-01 is indexed in
[`site/site-tokens.json`](site/site-tokens.json). Its
[`site/lesson-rules.css`](site/lesson-rules.css) excerpt records selectors and rules from
the lesson renderer. The excerpt depends on site-level variables and markup. Standalone
web previews use [`tokens.css`](tokens.css) and the web-preview kit.

| Surface | Rules visible in the stylesheet |
|---|---|
| Lesson text | Body paragraphs are 14 px with 32 px line height, light weight in Persian and regular weight in LTR. Headings use Dana and strong foreground. Paragraph alignment follows reading direction. |
| Code | Inline code uses the tertiary background and the Consolas stack at 14/22 px. Code blocks use the same stack, LTR direction and horizontal scrolling. CodeMirror has separate rules. |
| Images and links | Images are centered with an XL radius and subtle divider border. Links use secondary brand color and a hover underline. |
| Multiple choice | Checked options use secondary border and background. After checking, success and destructive tokens distinguish correct and wrong options, retaining default foreground. Unselected answers can use disabled foreground. |
| Question panel | The panel is fixed at the bottom and expands from zero height to full height. |
| Progress and badges | Progress uses a tertiary track and a green fill in the green variant. Text badges use 10 px black-weight text. |

Use the Figma Courses screenshots to verify overall arrangement, feedback screens and
end-of-chapter or end-of-course states. The web preview's exact inline mobile height
is still open.

The [Figma export index](../../../../docs/figma-export-list.fa.md) links to the seven
reference images stored in the repository.
