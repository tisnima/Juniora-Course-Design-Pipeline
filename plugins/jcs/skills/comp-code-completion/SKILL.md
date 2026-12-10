---
name: comp-code-completion
description: >
  Build or review a Juniora code-completion question (سوال تکمیل‌کردنی کدی,
  assignment_item_code_completion_question, %code_completion_question_<slug>%):
  the local YAML format, the [[blank]] syntax, the trap-button rule (3+ blanks
  no trap, 1-2 blanks exactly one), no second valid arrangement, expected
  output, wrong-answer feedback per common mistake, first-try target, and the
  MCP payload (codes JSON string, codes_hash). Use whenever creating, fixing or
  checking code-completion questions or when lint/test report LC-004, T-002
  or T-003.
---

# Code-completion questions (CC)

## Local file: `content/cNN/lNN/components/<slug>.yaml`
```yaml
type: code_completion
slug: cu-st-l01-print
outcome: O1
assesses: [print]
cc_type: python              # python | web
codes:
  main.py: '[[print]]("سلام!")'
extra_buttons: [show]        # traps: wrong buttons shown next to the right ones
show_preview: true
expected_output: "سلام!\n"   # what the solved code prints (python); checked by jcs test
correct_answer_text: "درسته! print یعنی چاپ کن."
wrong_answer_text: "دستور چاپ در پایتون `print` هست. `show` برای پایتون معنایی نداره."
common_mistakes: [show]      # what kids really pick; used by cc-breaker and the feedback
```
`[[x]]` is a blank whose correct button is `x`. The learner fills blanks by tapping
buttons (the correct ones + `extra_buttons`), in any order they like.

`((x))` is a typed blank: the learner types the answer instead of tapping a button
(e.g. `<((h1))>Hello</h1>`). The site supports both; a question may use only one kind or mix them.
The write guard (G3) accepts either, so do not rewrite typed blanks as buttons just to pass it.

## Rules (lint LC-004, test T-002/T-003)
1. **Trap rule** (Nima, 2026-10-13): 3+ blanks → no trap; 1-2 blanks → exactly one trap.
   A per-question exception needs `trap_override: <reason>` and a line in decisions.md.
2. **One right arrangement.** No other placement of the available buttons may give the
   same output (e.g. `print([[2]] + [[3]])` is ambiguous). `jcs test` tries every arrangement.
3. **Every trap matters.** A trap must change the result or fail; otherwise it is noise.
4. **Teach before testing** (R19): every keyword, quote style and symbol in a blank was
   shown in an earlier step. Blanks are not swappable copies of each other.
5. **First-try 70-90%** (R7); a CC predicted below 50% is rejected (R8). Fewer blanks
   early in a lesson, more later.
6. `wrong_answer_text` names the most common mistake and the way out, in one or two
   sentences, no emoji. It is the only wrong-answer text the site shows, so aim it at the
   trap.
7. `show_preview: true` for python so the learner sees the result.
8. `cc_type: web` for HTML/CSS/JS; the test then compares the produced source text.

## MCP payload (sync, M4)
- `codes`: JSON string of the `codes` map: `{"main.py": "[[print]](\"سلام!\")"}`.
- `codes_hash`: any stable hash of `codes`. Changing it invalidates earlier submissions,
  so in revise mode keep it unless the code changed.
- `extra_buttons`: a string. Known records contain a single button; the separator for
  several buttons is not confirmed yet: check one live record with
  `get-assignment-item-code-completion-question-full-tool` before the first sync with
  two or more traps, and record the answer in `knowledge/mcp-gaps.yaml`.
- Translatable fields (`correct_answer_text`, `wrong_answer_text`) as `{"fa": "…"}`.
