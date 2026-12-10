---
name: comp-multi-choice
description: >
  REQUIRED before creating, updating, reviewing or fixing any Juniora
  multi-choice question (assignment_item_multi_choice_question, سوال
  چندگزینه‌ای, %multi_choice_question_<slug>%). The `answers` value inside
  `data` MUST be an index→true map ({"2":true}), NOT an array ([2]); the MCP
  tool description says int[] and is WRONG, and an array silently marks the
  FIRST choice correct for every student. Also covers how to write the
  question: one correct answer, 2-4 choices, no trick edge cases, balanced
  correct-answer positions, explanation text, LTR choices for code.
---

# Multi-choice questions (MCQ)

## 1. The format rule (blocking)

`data` is translatable: `{"fa": "<JSON string>"}`. The string decodes to:

```json
{"is_multi": false, "choices": ["الف", "ب", "ج", "د"], "answers": {"2": true}}
```

- `answers` is an **object keyed by the 0-based choice index**, values `true`.
  `{"2": true}` = the **third** choice.
- Multi-answer (`is_multi: true`): one key per correct index, `{"0": true, "3": true}`.
  Avoid multi-answer in courses (R20); use it only if the spec allows it.
- **Never** `"answers": [2]`. The site checks each choice index in `answers`; with
  `[2]`, index 0 holds `2` (truthy), so choice 0 is marked correct. This silently
  broke all 12 `hackv2_mcq_*` questions (ids 6071-6082, fixed 2026-09-09).
- The PreToolUse hook blocks array answers, out-of-range indices, `false` values and
  single-answer questions with ≠ 1 correct index. Correct the payload; do not bypass.
- After writing, re-read with `get-assignment-item-multi-choice-question-full-tool`
  and check the correct indices in `data.fa`. When they run from 0, the site returns a list
  of `true`: `[true]` = `{"0": true}`, `[true, true]` = `{"0": true, "1": true}`. That is
  healthy; a list of numbers is not. Reference record with the map form: id 229.

Full create payload:
```json
{
  "slug": "cu-s1-print-quotes",
  "title": {"fa": "کدوم خط، کلمهٔ سلام رو چاپ می‌کنه؟"},
  "data": {"fa": "{\"is_multi\":false,\"choices\":[\"print(سلام)\",\"print(\\\"سلام\\\")\",\"\\\"سلام\\\"print\"],\"answers\":{\"1\":true}}"},
  "description": {"fa": "متن باید داخل کوتیشن باشه تا پایتون بفهمه متنه، نه اسم یه متغیر."},
  "correct_answer_text": {"fa": "آفرین! کوتیشن یعنی «این متنه»."},
  "wrong_answer_text": {"fa": "به کوتیشن‌ها دقت کن؛ متن باید بینشون باشه."},
  "force_ltr_choices": true
}
```

## 2. Writing rules

| # | rule | why |
|---|---|---|
| M1 | Exactly one correct answer, unambiguous under any reasonable reading. | R20; mcq-breaker hunts second readings |
| M2 | 2-4 choices; distractors are real misconceptions from the spec, not jokes. | first-try 70-90% (R7) |
| M3 | Ask only what was taught in this lesson or before (traceability, R22). The theory text must not repeat the exact example of the question. | R22 |
| M4 | No «همهٔ موارد», «هیچ‌کدام», negative stems («کدوم درست نیست»), or trick edge cases. | R10, R20 |
| M5 | Stem short enough to read fully on a 360 px screen with its choices. | R10 |
| M6 | Correct position balanced across the course (each index used ±1 of the mean); no «the longest choice is right». | mcq-breaker |
| M7 | `description` explains WHY in 1-2 sentences; leave it empty if there is nothing useful (a one-line flip card looks broken). | catalog |
| M8 | `wrong_answer_text` points to the fix, not just «غلطه». | R7: being stuck, not being wrong, makes learners quit |
| M9 | `force_ltr_choices: true` when choices are code or identifiers. | RTL rendering |
| M10 | Zero emoji in assessments. | house rule |
| M11 | The token `%multi_choice_question_<slug>%` is the last element of its subsection; one question per subsection. | catalog |

Difficulty ramp inside a lesson: recall → distinguish → mini-case → «این کد چی چاپ می‌کنه؟».

## 3. Local file (course workspace)

`content/cNN/lNN/components/<slug>.yaml`:
```yaml
type: multi_choice
slug: cu-s1-print-quotes
title: "کدوم خط، کلمهٔ سلام رو چاپ می‌کنه؟"
choices: ['print(سلام)', 'print("سلام")', '"سلام"print']
correct: [1]            # 0-based; converted to {"1": true} at sync
is_multi: false
force_ltr_choices: true
description: "متن باید داخل کوتیشن باشه تا پایتون بفهمه متنه."
correct_answer_text: "آفرین! کوتیشن یعنی «این متنه»."
wrong_answer_text: "به کوتیشن‌ها دقت کن؛ متن باید بینشون باشه."
outcome: O1             # traceability to spec.outcomes
```
`jcs sync` builds the MCP payload (map form) from this file. Never hand-write
`answers` arrays anywhere, including local notes.
