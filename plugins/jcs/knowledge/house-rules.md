# House rules

Dated decisions from people. They override every skill default. Newest first.
Format: `- YYYY-MM-DD [source] rule (why)`. When a rule can be checked by a
machine, turn it into a lint/guard rule and note the rule id here.

- 2026-12-10 [user] Courses built with the agents are tried in track `agent-playground`
  (id 22) and every course there stays **disabled**. Tech team: a disabled course is hidden
  from learners but is on the site, visible to admins (also on a phone) and counted in
  Metabase. Enforced: manual-steps.md, guard G7.
- 2026-12-10 [user] Lesson previews use the site font Dana (DanaFaNum); `jcs preview` copies
  the installed font into the private preview folder.
- 2026-12-10 [user] Three gates: «طرح دوره» (spec + blueprint on one page, blueprint.md),
  «درس نمونه» (with the phone preview), «انتشار». Replaces the 2026-11-30 four-gate rule
  (spec and blueprint were reviewed twice). Plan and sample can be approved by a chat reply;
  publish only with `/jcs:approve publish`. Enforced: `state approve --via chat`.
- 2026-12-10 [user] Everything the human reads is plain spoken Persian with no internal
  codes (R17, SPEC-016, O1, c01/l03, slugs), and each gate page opens with ≤ 5 questions
  for the human, each with a recommendation (`.jcs/questions.yaml`). Details live in
  separate files the human does not have to read (why: long English decision logs made
  the gates impossible to judge).

## Defaults set when the plan was approved (2026-11-29)
- 2026-11-29 [plan] Emoji: max 1 per teaching paragraph, only at its end; 0 in assessments. (Latest team decision, Git course; overrides the live style guide's 2-3.)
- 2026-11-29 [plan] `#` heading only in the first subsection of a lesson, `##` after, as in the live style guide.
- 2026-11-29 [mattermost #4] MCQ `answers` is always a map `{"i": true}`. Enforced: guard G1.
- 2026-11-29 [plan] Fonts and colours come from J-Kit (DanaFaNum / Nunito, #a0e747). Never Vazirmatn or the old juniora-skill brand.css.
- 2026-11-29 [plan] Light narrative arc (learner is the maker) is allowed; long stories are not.
- 2026-11-29 [plan, R2] No separate 3-step «محک» section; spread assessment inside 4-8-step sections unless a human approves the old pattern for a course.
- 2026-11-29 [user] Track characters: Python = کدآپ, JB = کدپلاس, hooded figure = هک. Narrator = هوشا.
- 2026-12-01 [site CSS] Code font for web previews: use the lesson renderer's Consolas stack.
- 2026-11-30 [user] Human-facing Persian uses the platform's words: **بخش** (section) and
  **زیربخش** (subsection), never «گام». (`steps` stays as the YAML key; one step = one زیربخش.)
- 2026-11-30 [user] Courses are self-paced (the learner can open the next lesson right away):
  the lesson-closing hook is a **next-lesson hook** (`next_hook`, «قلاب درس بعد»), never «فردا».
- 2026-11-30 [user] Show a course as its track + title (`وب‌آپ · سطح ۱ (web-1)`), not a bare slug.
- 2026-11-30 [user] By default a course recommends **no next course**: spec `conversion` and
  blueprint `leads_to` stay empty unless the human asks for one (then it must be a real course).
- 2026-11-30 [user] Persian orthography follows the Academy's «دستور خطّ فارسی»
  (skills/persian-style/references/academy/). The ezafe after a silent «ه» is written «هٔ»
  («دورهٔ بعدی»), not «ه‌ی», although the live Juniora style guide shows «ه‌ی» (LL-014).
- 2026-11-30 [user] Tashdid only where a word would be misread, not on every word (the
  Academy's «required in beginner teaching texts» rule is not adopted).
