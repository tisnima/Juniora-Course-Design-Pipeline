---
name: lesson-writing
description: >
  Write the text of one Juniora microlearning lesson from its blueprint: the
  file format of a lesson (lesson.yaml, one Markdown file per step with front
  matter, components/<slug>.yaml), how a step is built (one idea, intuition
  before definition, example, then the component as the last element),
  section openers and hooks, the next-lesson hook, code blocks the learner runs,
  narrative voice and Hoosha, and the lint/test loop until the lesson is
  clean. Use when writing, rewriting or reviewing lesson text, or when asked
  how a Juniora lesson or step should look.
---

# Lesson writing

`CLI` = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"` (macOS: `python3`). Work inside the
course workspace. Also load `persian-style` (voice and spelling) and `retention-playbook`.

## 0. Start from the scaffold
`CLI scaffold c01/l01 --path <ws>` creates, from `blueprint.yaml`:
```
content/c01/l01/lesson.yaml            id, title, kind, icon, has_editor, goal, next_hook, sections
content/c01/l01/s1-01.md … s2-06.md    one file per step (= subsection on the site)
content/c01/l01/components/<slug>.yaml one stub per planned component
content/c01/l01/media.md               media briefs from the blueprint
```
Every stub has `TODO`. Replace all of them. Never rename a file or a slug, never add or
drop a step: the blueprint (approved at the plan gate) is the contract. If a step truly does not
work, write why in `.jcs/decisions.md` and tell the orchestrator; do not change structure alone.

Step file:
```markdown
---
id: s1-02
title: "کدوم درسته؟"
---
## کدوم درسته؟

یکی دو جمله که فقط همون چیزی رو آماده می‌کنه که سؤال می‌پرسه.

%multi_choice_question_cu-st-l01-quotes%
```

## 1. One step = one idea
- 2-6 short lines of prose (≤ 80 words per paragraph, ≤ 30 per sentence), then at most
  one code block or image, then the component token if the blueprint planned one.
- Order inside a step: hook or question → intuition → example → name the idea.
  Intuition before definition: show `print("سلام")` working before saying «تابع».
- The **first step of the lesson** starts with `# <lesson title>`; every other step uses
  `## <step title>`. Never bold a heading.
- A question token is the **last line** of its step, alone, with a blank line before
  and after. One question per step. Nothing after it (no image, no text).
- Ask only what this step or an earlier one taught (traceability, R22). The text right
  before a question must not contain the question's exact example.

## 2. Sections, lesson, hooks
- First step of a section = action, image or a question, as the blueprint `opener` says (R1).
- Last step of a section (not the lesson's last): one line that makes the next section
  wanted («ولی ربات هنوز اسم تو رو نمی‌دونه…») (R1).
- Last step of the lesson: what the learner built today + the `next_hook` (never «فردا») from
  lesson.yaml, as a concrete promise (R15). Never «در درس بعد X رو یاد می‌گیریم» in other steps.
- Never start a lesson with goals, a syllabus or «در این درس یاد می‌گیریم که…» (R6).
  Start with doing: «دکمهٔ اجرا رو بزن و ببین چی می‌شه.»
- Errors are introduced only after a win, as detective work on something the learner has
  already seen (R14). No broken code in a starter (R18).

## 3. Code in prose
- Code the learner runs: ```` ```python-editor ```` (or `cpp-editor`). Read-only code:
  ```` ```python ````. Every block must run: `CLI test` executes it with warnings as errors.
- If the code reads input, put `<!-- stdin: نیما | 12 -->` on the line before the block so
  the test can feed it.
- Inline code in backticks: `print`, `input()`. Keep Persian outside the backticks so
  RTL/LTR do not mix: «دستور `print` متن رو چاپ می‌کنه».
- More: `references/code-block-prose.md`.

## 4. Voice
Spoken, warm, «تو». The learner is the maker («ربات تو»). Hoosha (هوشا) may speak in a
short aside; the track character appears only as a guest on its own track. Light story
(the theme from the spec) is welcome; long stories are not. `references/storytelling.md`.

## 5. Media
Where the blueprint has `media`, put `[[IMAGE_PLACEHOLDER: <short Persian description>]]`
on its own line and keep the brief in `media.md`. Text must never live only inside an
image. Placeholders block publishing (LS-010) until media is ready (skill `media`).

## 6. Done = clean
```bash
CLI lint --lesson c01/l01 --path <ws>     # LS/LL/LC rules
CLI test --lesson c01/l01 --path <ws>     # runs every code block and code-completion
```
Zero errors. Warnings are fixed or justified in `.jcs/decisions.md`. LS-010 (placeholders)
may stay only for media that a human must still make. Components are written with skills
`comp-multi-choice`, `comp-code-completion`, `comp-other` (often by `component-builder`).
