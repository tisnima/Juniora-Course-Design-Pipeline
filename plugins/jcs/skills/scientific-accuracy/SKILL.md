---
name: scientific-accuracy
description: >
  Keep Juniora lessons correct: every code sample runs and prints what the
  text claims, no contradictions between lessons, no planted misconceptions,
  one consistent glossary per course, sources for factual claims, age-
  appropriate content, and the safety rules for sensitive topics (security
  and hacking only defensive with fictional brands, AI tools and personal
  data, money). Use when writing or reviewing lesson content, when a claim or
  example might be wrong or oversimplified, or for any hack, AI, finance or
  health-related course.
---

# Scientific accuracy

## 1. Code is evidence
- Every claim about what code does must be backed by code that `jcs test` runs. If the
  text says «این کد ۳ خط چاپ می‌کنه», the block must print exactly 3 lines.
- Code-completion: `expected_output` is filled and equals what the solution prints (T-002).
- Don't simplify into a falsehood. «print متن رو نشون می‌ده» is fine for a 9-year-old;
  «print فقط با متن کار می‌کنه» is false (it prints numbers too). Simplify by leaving out,
  never by saying something untrue that a later lesson must undo.

## 2. One course, one truth
- Glossary: every concept id in `blueprint.yaml` → `concepts` has one Persian name. Use
  that name everywhere; don't switch between «متغیر» and «جعبه» unless the course defines
  the metaphor once and keeps it.
- Contradictions to hunt across lessons: operator precedence examples, 0- vs 1-based
  counting, what counts as «متن», naming rules, the same example with different output.
- When a later lesson refines an earlier simplification, it says so explicitly
  («قبلاً گفتیم X؛ حالا دقیق‌ترش رو ببینیم»).

## 3. Misconceptions
The spec lists `pedagogy.misconceptions`. Each one is addressed by at least one step and,
where possible, a distractor or trap that catches it. Never plant a new misconception in a
distractor's explanation: `description` and `wrong_answer_text` must be true statements.

## 4. Facts and sources
Facts outside code (history, statistics, how AI or the internet works) need a source in
`spec.accuracy_safety.sources` or in a comment in `media.md`/decisions. No invented
numbers. Dates and names are checked. If unsure, leave it out.

## 5. Sensitive topics
- **Security / hacking (track hack-1):** defensive only. Attacks are explained so the
  learner can recognise and stop them; no working exploit steps against real systems.
  Fictional brands, sites and people only (no real banks, apps, schools). Passwords and
  OTPs in examples are obviously fake. The hacker character is white-hat.
- **AI tools:** no real personal data in prompts; say that AI can be wrong and the learner
  checks the output; respect the age limits of external tools (see the course spec).
- **Money / finance:** examples, not advice; no real brands or investment products.
- **Everyone 9-16:** no violence beyond cartoon level, no fear-based motivation, girls in
  illustrations wear hijab, examples from school, games, family and Iranian daily life.

## 6. Done
`jcs test` has no errors, the glossary is consistent, every misconception in the spec is
addressed, and every factual claim has a source or was removed.
