---
name: persian-style
description: >
  Juniora's Persian writing style for kids and teens: spoken warm register
  with «تو» (می‌شه، می‌تونی، not می‌شود/می‌توانید), half-spaces (ZWNJ), Persian
  ی/ک, «» quotes, no em dash, no comma before «و», Persian digits in prose,
  emoji limits, clichés to avoid, English terms in Persian text, and the LL
  lint rules that check them. Use whenever writing or editing any Persian
  text for Juniora (lessons, questions, feedback, chatbot prompts, nudges) or
  when `jcs lint` reports LL-xxx findings.
---

# Persian style

Full rules: `references/persian-rules.md` (voice, structure, punctuation, English terms)
and `references/persian-spelling.md` (canonical spellings, ZWNJ cases, homophones).
Emoji: `references/emoji-rules.md`. `knowledge/house-rules.md` wins over all of them.

## The ten rules that matter most

| # | rule | lint |
|---|---|---|
| 1 | Spoken register, address the learner as «تو»: می‌شه، می‌تونی، می‌کنه، بذار. Never می‌شود، می‌باشد، می‌توانید، نمایید، جهت، لذا. | LL-007 |
| 2 | Half-space (U+200C) after می/نمی and in می‌شه، کتاب‌ها، بزرگ‌تر، درس‌نامه، جست‌وجو. Never a plain space or nothing. | LL-002 |
| 3 | Persian ی and ک only (never Arabic ي ك). | LL-001 |
| 4 | Quotes in prose are «…». ASCII quotes only inside code. | LL-004 |
| 5 | No em dash (—) anywhere. Use a comma, a colon or two sentences. | LL-003 |
| 6 | No comma right before «و». | LL-005 |
| 7 | Persian digits (۰-۹) in prose; Latin digits only in code and inline code. | LL-010 |
| 8 | ≤ 30 words per sentence, ≤ 80 per paragraph; one idea per paragraph. | LL-009 |
| 9 | Emoji: max 1 per teaching paragraph, at its end; none in questions, choices, feedback. | LL-006 |
| 10 | No clichés or filler: قلب تپنده، منحصربه‌فرد، دنیای شگفت‌انگیز، لازم به ذکر است… | LL-008 |

## English terms
First use: Persian word, then the English term in parentheses, once: «حلقه (*loop*)».
After that, the Persian word. Code identifiers stay in backticks: `print`. Keep the
English load low; the reader is a child.

## RTL/LTR traps
- Put punctuation outside backticks: «دستور `print()` رو بنویس.» not «`print()`رو».
- Persian button labels in quotes: «دکمه‌ی **اجرا** رو بزن».
- A paragraph starting with an English word still reads RTL on Juniora; do not add
  alignment macros.

## Machine checks and their limits
`jcs lint` masks inline code, tokens, URLs and link targets before checking. LL-002 knows
nouns that start with «می» (میز، میوه، میانگین، میلیون…); if it flags a real noun, add it to
`MI_NOUNS` in `cli/jcs/lint.py` with a test, not a per-course ignore.
The server tool `validate-persian-style-tool` is run once per lesson at sync time (M4);
its findings are advisory where they disagree with these rules.
