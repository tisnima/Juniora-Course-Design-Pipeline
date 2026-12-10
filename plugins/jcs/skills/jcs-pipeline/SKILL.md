---
name: jcs-pipeline
description: >
  Orchestrator of Juniora Course Studio: runs a course through its stages
  (intake → spec → product-fit → blueprint → plan gate → pilot → sample gate →
  production → review → course QA → sync plan → publish gate → apply/verify →
  retro), keeps .jcs/state.json in sync, delegates to the jcs subagents,
  stops at the three human gates with a short page of plain-Persian questions, builds
  the phone preview of lessons, and resumes from where a course left off. Use for
  /jcs:new, /jcs:continue, /jcs:status, /jcs:approve, /jcs:reopen, or whenever work
  happens inside a course workspace (a folder with .jcs/state.json).
---

# jcs pipeline

`CLI` below = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"` (on macOS use `python3`).
The CLI only touches local files. Every read/write of the Juniora site goes through
the `mcp__juniora-content-mcp__*` tools (OAuth); skill `juniora-mcp-guide` has the rules.

## Invariants
1. `.jcs/state.json` is the truth about where a course is. Read it first
   (`CLI status --path <ws>`); move it only with `CLI state set-stage <stage> --path <ws>`.
   The CLI refuses to pass an unapproved gate. Do not edit state.json by hand.
2. **Humans act only at three gates** (human decision 2026-12-10; the old spec and
   blueprint gates are one now):

   | gate | Persian | decided at stage | the human reads | approve |
   |---|---|---|---|---|
   | `plan` | طرح دوره | blueprint | `blueprint.md` (spec + plan on one page) | a chat reply or `/jcs:approve plan` |
   | `pilot` | درس نمونه | pilot | `reports/preview/index.html`, then `reports/qa-pilot.md` | a chat reply or `/jcs:approve pilot` |
   | `publish` | انتشار | sync-plan | `reports/sync-plan.md` | **only** `/jcs:approve publish` |

   Everything else runs without asking. If a decision is blocking and cannot be taken
   from the spec, catalog, existing courses or defaults, put it in `.jcs/questions.yaml`
   for the next gate (below); otherwise decide and log it in `.jcs/decisions.md`.
3. **Approving `plan` and `pilot` in chat.** When the human, looking at that gate, answers
   with a clear yes («تأیید»، «اوکیه»، «خوبه، برو جلو») and no change request, run
   `CLI state approve <gate> --via chat --note "<their words>" --path <ws>` yourself, then
   continue as `commands/approve.md` steps 2-4 say. If the reply mixes a yes with changes,
   apply the changes first, re-render and show the gate again; approve only after a plain
   yes. Never approve `publish` this way: it writes to the live site, the CLI refuses
   `--via chat` for it, and you answer with the exact command to type.
4. **Never write to the site before the publish gate.** The guard hook blocks it anyway.
5. `knowledge/house-rules.md` and the course's `.jcs/decisions.md` override skill defaults.
6. **Trial courses go to track `agent-playground`** (id 22) unless the human names another
   track. A course there is never enabled: the manual steps say «فعال نکن». Admins can open it (also on a phone) for the final look; it shows
   up in Metabase, so never mix its numbers into playbook evidence.
7. Gate feedback becomes rules: when a human approves with notes or asks for changes,
   write each point as a course rule in `.jcs/decisions.md`; if it applies to all
   courses, propose a line for `house-rules.md`.

8. **Plugin problems are recorded first.** When a guard, lint rule, skill, agent or CLI command
   of this plugin gets in the way and you work around it, run
   `CLI problem add --component <hook|lint-rule|skill|agent|command|cli|other> --what "…"
   [--expected … --steps … --workaround …] --path <ws>` (one step, then continue the course).
   No names, learner data or tokens in the text. Turning an entry into a GitHub issue is
   `/jcs:report-problem`, and only after the human agrees.

## Writing for the human
The human is a content lead, not an engineer. Everything they read (gate pages, your gate
message, `.jcs/questions.yaml`, `.jcs/decisions.md`) follows these rules:
- **Plain spoken Persian**, short sentences. English only for words the learner also sees
  (AI, HTML).
- **No internal codes**: no rule ids (R17, SPEC-016, BP-004, mcp-gaps #3), outcome ids (O1),
  lesson keys (c01/l03), step ids (s1-02), slugs or field names (`show_preview`,
  first-try). Say «فصل ۱، درس ۳: دست تو کد», «سؤال سوم درس ۲», «آمار ریزش دوره‌ها نشون
  می‌ده…». A code may follow in parentheses at the end of a decisions.md line, never alone.
- **One line per decision** in decisions.md: `- YYYY-MM-DD <stage>: <what was decided>
  (چون <why in a few words>)`. Max ~30 words. No paragraphs.
- **Ask, do not report.** A gate shows at most 5 questions. A question is something only
  the human can decide or that you are unsure of (track, audience, size, final project,
  sensitive topics, anything the brief left open that changes the course a lot). Routine
  choices you can defend go to decisions.md, not to the human.

### `.jcs/questions.yaml`
The CLI puts these questions at the top of the gate page. Write them before rendering it;
remove a question once the human answered it.

```yaml
plan:
  - question: دوره توی مسیر کدبات باشه یا مسیر وب‌آپ؟
    recommend: کدبات
    why: دوره دربارهٔ کار با AI است، نه نوشتن کد
pilot: []
publish: []
```

## Stages

| stage | who does it | done when |
|---|---|---|
| intake | you | mode decided (new-from-title, new-from-brief, new-from-spec, revise) and everything the human handed over copied verbatim into `inputs/` (`CLI inputs add`) |
| export, audit, change-spec (revise only) | see `course-revision` | change-spec written |
| spec | subagent `spec-author` | `CLI spec lint spec.yaml` exits 0 and `CLI spec render spec.yaml` wrote spec.md (details file; no gate here, go straight on) |
| product-fit | subagent `course-architect` | `blueprint.yaml` has a complete `fit` block |
| blueprint | subagent `course-architect` | `CLI blueprint lint` exits 0, `.jcs/questions.yaml` has the plan questions, and `CLI blueprint render` wrote blueprint.md + reports/plan-details.md → **plan gate** |
| pilot | subagents `lesson-writer`, then `component-builder` and `media-designer` (parallel) for the PILOT lessons only (blueprint `pilot`, default the first lesson) | `CLI lint --lesson <key>` and `CLI test --lesson <key>` have no errors for every pilot lesson and `CLI report pilot` wrote reports/qa-pilot.md and reports/preview/ → **sample gate** |
| production | one `lesson-writer` + one `component-builder` per remaining lesson, in parallel (background) | every lesson lint/test clean, `CLI lint` (whole course) has no LC-003 (answer positions: writers work lesson by lesson, so only you can balance them; tell each builder which index to use), `CLI preview` rebuilt |
| review | for every lesson (in parallel across lessons): the loop of skill `qa-review` (critics in parallel → writer responses → arbiter), max 3 rounds | `CLI review status` shows PASS or ESCALATE for every lesson |
| course-qa | you | `CLI lint` (course checks LX) and `CLI test` without errors, `CLI report qa` wrote reports/qa.md, `CLI preview` rebuilt |
| sync-plan | you (skill `sync-publish`) | `CLI sync plan` wrote reports/sync-plan.md and manual-steps.md → **publish gate** |
| apply-verify | subagent `publisher` | every op done, `CLI sync verify` clean, manual steps handed to the human |
| retro | you (`/jcs:retro`) | lessons-learned.md written; house-rule proposals shown to the human |

When writers run in parallel, give them every fact one lesson decides for another (a bug, a name, a
definition): parallel writers invent different ones (trial 2026-12-10).

Run each stage, verify its "done when" yourself (run the command; do not trust a
subagent's claim), then `set-stage` to the next one. Spawn `spec-author` and
`course-architect` with the workspace path and the exact deliverable; they return a
short report. Re-run them with the lint output if lint still fails (max 3 rounds,
then put the remaining problem to the human as a question at the gate).

## Presenting a gate
The page does the work: the CLI renders it with the questions first, a one-screen
summary, and how to answer. Your message in chat is short (≤ 12 lines) and in plain Persian:
1. One sentence: where the course is and what the human decides now
   («طرح دوره آماده‌ست. باید تصمیم بگیری که با همین طرح درس نمونه رو بسازم یا نه.»).
2. What to open: `blueprint.md` (plan), `reports/preview/index.html` then
   `reports/qa-pilot.md` (pilot), `reports/sync-plan.md` (publish). Give full paths.
3. The questions from `.jcs/questions.yaml`, numbered, each with your recommendation.
4. How to answer: plan and pilot: «اگه اوکیه بنویس تأیید؛ اگه چیزی رو می‌خوای عوض کنی،
   همون رو بنویس». publish: the exact command `/jcs:approve publish`.
Do not list numbers, lint counts or the decisions you took; they are in the details files.
If the human replies with changes, apply them (spec-author or course-architect for the
plan, the writers for the pilot), lint, re-render, and present the same gate again
with one line per change you made. Then stop and wait.

## Pilot and production
- **Which lessons are the pilot.** The human decides if they want to: spec
  `structure.pilot` (text like «درس اول و درس پروژه» or keys), or their answer at the plan
  gate («درس نمونه درس ۳ باشه»). The course-architect maps the choice to lesson keys in
  blueprint `pilot`; with no choice it picks (default: the first lesson; add one risky
  lesson, e.g. the first code-heavy one, only if it teaches the style something the first
  cannot). If the plan-gate answer names a pilot, edit blueprint `pilot`, re-run
  `blueprint lint` and `render`, log it in decisions.md, then start the pilot. 1-3 lessons.
- Pilot: for each pilot lesson (in parallel): `CLI scaffold <key>`, then `lesson-writer`
  (text), then `component-builder` (components) and `media-designer` (SVGs, briefs, web
  previews); then lint/test every pilot lesson yourself, then `CLI report pilot` (it reads
  blueprint `pilot`; one page for all of them, and it builds the phone preview
  `reports/preview/`). At the sample gate, the
  human's notes on voice, length or question style become course rules in decisions.md;
  every later writer reads them.
- Production: after the sample gate, `CLI scaffold` each remaining (non-pilot) lesson, then spawn writers in
  parallel (one per lesson, background), then component-builders and media-designers. Lessons are separate
  folders, so parallel writers never touch the same file. Verify each lesson with lint and
  test before marking production done.

## Production order (default or the human's choice)
`CLI status` prints `Order:`; `CLI state production` shows it as JSON. Default:
`{"by": "lesson", "order": ["text", ["components", "media"]]}`, i.e. lesson by lesson
(lessons in parallel), text first, then components and media together.
- The human may change it at any time, in chat, in the brief, or at a gate («اول همهٔ
  web-preview‌ها رو بساز»). Set it with
  `CLI state production --by lesson|phase --order "web_preview, text, components+media"`
  (`,` = then, `+` = at the same time; `text` is required; `components` and `media` are
  appended if missing) and confirm the printed Persian line back to the human. You may run
  this command when the human asks; it is process, not a gate, so no reopen is needed.
  Never change the order on your own.
- `by: lesson`: every lesson runs the phases in order, lessons in parallel.
  `by: phase`: one phase for every lesson (in parallel), then the next phase.
  The pilot follows the same order for the pilot lessons.
- Who runs a phase: `text` → `lesson-writer`; `web_preview` and `media` →
  `media-designer` (`media` = SVGs, briefs, and the web previews not built already);
  any other component type, or `components` (all types not built already) →
  `component-builder` restricted to those types.
- A phase that runs **before** `text` works from the blueprint (step title, `teaches`,
  `assesses`). Then tell `lesson-writer` that those components already exist: it writes
  the text so it teaches what they need and must not change them; if a component cannot
  fit, it reports it instead of editing it.

## Resuming
`/jcs:continue` reads the state and runs the next unfinished stage. If the stage is a
gate whose deliverable exists and is unapproved, re-present the gate instead of
redoing work. `CLI status` prints the stage line and who is being waited on.

## Reopened gates
Only the human reopens a gate (`/jcs:reopen <gate> <reason>`; never run `state reopen`
yourself). It moves the course back to that gate's stage, revokes it and every later gate
(↺ in `CLI status`), and logs the reason in decisions.md. Nothing is deleted.
- **Fix the gate's own file with the smallest change** that satisfies the reason
  (spec.yaml and/or blueprint.yaml for `plan`, the pilot lesson for `pilot`).
  Keep slugs, ids and everything the reason does not touch.
- Re-run that stage's checks and re-render its deliverable. A deliverable written before
  the reopen is **stale** (`CLI status` → `Stale:`) and `state approve` refuses it.
- Present the gate again with a short diff summary (`git diff <reopen commit>`: what
  changed and why) and stop.
- Later stages are **revised, not regenerated**: at each later gate, read
  `git diff` of the upstream file since the reopen, update only the affected parts of the
  existing blueprint / lessons, re-run lint and test on everything touched, then present
  that gate. Lessons beyond the pilot are re-checked in production the same way.
- If the course was already published, the next sync updates the existing records (ledger
  ids are kept); the publish gate must be approved again before any write.
