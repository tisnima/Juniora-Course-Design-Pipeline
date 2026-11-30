---
name: comp-other
description: >
  Build or review the smaller Juniora components: completion (typed short
  answer checked by regex, سوال تکمیل‌کردنی, %completion_question_<slug>%),
  interactive (opinion question with per-choice feedback, سوال تعاملی,
  %interactive_question_<slug>%), dataset, form, blockpy editor, and the
  built-in AI for Oceans and video tokens. Covers the local YAML formats,
  regex sample testing (≥10 positive, ≥3 negative, Persian/Latin digits,
  ZWNJ, Arabic ی/ک), when to use each, and the per-chapter caps. Use for any
  of these components or when lint reports LC-005 or LC-007.
---

# Other components

## Completion (typed answer): use sparingly (R9)
Only when the answer is short and unique (a number, one word). Otherwise use MCQ:
~46% of learners never typed an accepted answer in our data.
```yaml
type: completion
slug: cu-st-l02-lines
title: "چند خط؟"
content: "این کد ____ خط چاپ می‌کنه."        # ____ marks a blank; max 2 blanks
answers:                                     # one entry per blank → first/second_answer_regex
  - regex: '^\s*(۲|2|دو)\s*(تا)?\s*$'
    positive: ["2", "۲", "دو", " 2", "2 ", "دو تا", "2تا", "۲ تا", " دو ", "۲ "]   # ≥ 10
    negative: ["3", "۱", "سه"]                                                   # ≥ 3
description: "هر print یه خط چاپ می‌کنه."
correct_answer_text: "آره، ۲ خط."
wrong_answer_text: "تعداد print ها رو بشمار."
```
Positive samples must cover: spaces before/after, Persian and Latin digits, Arabic ي/ك
for words, with and without half-space, upper/lower case for Latin, with/without «ال»,
common unit words («تا»). `jcs lint` runs every sample (LC-005). Anchor with `^…$`.

## Interactive (no right answer)
For ice-breakers and «تو بودی چی کار می‌کردی؟». Max one per chapter.
```yaml
type: interactive
slug: vc-c01-what-to-build
title: "دوست داری اول چی بسازی؟"
choices: ["بازی", "کارت تبریک", "صفحه‌ی معرفی خودم"]
contents: ["عالیه! …", "…", "…"]     # one tailored reply per choice (2-4 choices)
```
Every reply is positive and points forward; none judges the choice.

## Dataset
A fixed table (+ chart) created through the MCP. Filterable datasets need the staff panel
(manual step). Keep ≤ 8 columns and ≤ 30 rows for mobile. Chart colours from J-Kit
(`#a0e747`, `#27a0e4`).

## Form, BlockPy, problems
- `%form_<slug>%`: surveys and open answers; rare inside microlearning.
- `%blockpy_<slug>%`: needs a toolbox with exactly the blocks taught so far.
- Problems (judged exercises) are assignment items, not tokens: skill
  `comp-code-exercise-judge`. Never in a starter (R18).

## Built-in tokens
- AI for Oceans levels: `%ai_for_oceans_fishvtrash%`, `…creaturesvtrashdemo%`,
  `…creaturesvtrash%`, `…short%`, `…long%`. External game: one-line intro and a clear goal
  before it; never in the first 10% of a course and never at a section start (R4, R5).
- Videos: `%video.aparat_<id>%` (more forms in skill `media`). ≤ 90 s in the first 10%,
  ≤ 180 s elsewhere, never opening a section, followed by an interaction (R5).
