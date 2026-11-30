---
name: jcs-pipeline
description: >
  Orchestrator of Juniora Course Studio: runs a course through its stages
  (intake → spec → gate 0 → product-fit → blueprint → gate 1 → pilot → gate 2 →
  production → review → course QA → sync plan → gate 3 → apply/verify →
  retro), keeps .jcs/state.json in sync, delegates to the jcs subagents,
  stops at the four human gates with a short decision summary, and resumes
  from where a course left off. Use for /jcs:new, /jcs:continue, /jcs:status,
  /jcs:approve, /jcs:reopen, or whenever work happens inside a course workspace (a folder
  with .jcs/state.json).
---

# jcs pipeline

`CLI` below = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"` (on macOS use `python3`).
The CLI only touches local files. Every read/write of the Juniora site goes through
the `mcp__juniora-content-mcp__*` tools (OAuth); skill `juniora-mcp-guide` has the rules.

## Invariants
1. `.jcs/state.json` is the truth about where a course is. Read it first
   (`CLI status --path <ws>`); move it only with `CLI state set-stage <stage> --path <ws>`.
   The CLI refuses to pass an unapproved gate. Do not edit state.json by hand.
   **Never run `state approve` yourself.** A gate is approved only by the human's
   `/jcs:approve` command; a reply like «اوکیه» in chat is not an approval: answer
   with the exact command to type.
2. **Humans act only at four gates**: gate 0 `spec`, gate 1 `blueprint`, gate 2 `pilot`,
   gate 3 `publish`. Everything
   else runs without asking. If a decision is blocking and cannot be taken from the
   spec, catalog, existing courses or defaults, collect all such questions and ask
   once; otherwise decide and log it in `.jcs/decisions.md` (date, decision, why).
3. **Never write to the site before gate 3.** The guard hook blocks it anyway.
4. `knowledge/house-rules.md` and the course's `.jcs/decisions.md` override skill defaults.
5. Gate feedback becomes rules: when a human approves with notes or asks for changes,
   write each point as a course rule in `.jcs/decisions.md`; if it applies to all
   courses, propose a line for `house-rules.md`.

## Stages

| stage | who does it | done when |
|---|---|---|
| intake | you | mode decided (new-from-title, new-from-brief, new-from-spec, revise) and everything the human handed over copied verbatim into `inputs/` (`CLI inputs add`) |
| export, audit, change-spec (revise only) | M4 | available from milestone M4 |
| spec | subagent `spec-author` | `CLI spec lint spec.yaml` exits 0 and `CLI spec render spec.yaml` wrote spec.md → **gate 0** |
| product-fit | subagent `course-architect` | `blueprint.yaml` has a complete `fit` block |
| blueprint | subagent `course-architect` | `CLI blueprint lint` exits 0 and `CLI blueprint render` wrote blueprint.md → **gate 1** |
| pilot | subagents `lesson-writer`, then `component-builder` and `media-designer` (parallel) for the PILOT lessons only (blueprint `pilot`, default the first lesson) | `CLI lint --lesson <key>` and `CLI test --lesson <key>` have no errors for every pilot lesson and `CLI report pilot` wrote reports/qa-pilot.md → **gate 2** |
| production | one `lesson-writer` + one `component-builder` per remaining lesson, in parallel (background) | every lesson lint/test clean |
| review | for every lesson (in parallel across lessons): the loop of skill `qa-review` (critics in parallel → writer responses → arbiter), max 3 rounds | `CLI review status` shows PASS or ESCALATE for every lesson |
| course-qa | you | `CLI lint` (course checks LX) and `CLI test` without errors, `CLI report qa` wrote reports/qa.md |
| sync-plan | you (skill `sync-publish`) | `CLI sync plan` wrote reports/sync-plan.md and manual-steps.md → **gate 3** |
| apply-verify | subagent `publisher` | every op done, `CLI sync verify` clean, manual steps handed to the human |
| retro | you (`/jcs:retro`) | lessons-learned.md written; house-rule proposals shown to the human |

Run each stage, verify its "done when" yourself (run the command; do not trust a
subagent's claim), then `set-stage` to the next one. Spawn `spec-author` and
`course-architect` with the workspace path and the exact deliverable; they return a
short report. Re-run them with the lint output if lint still fails (max 3 rounds,
then show the remaining findings to the human at the gate).

## Presenting a gate
Keep it short; the human reads only this:
1. What to review: the file path (`spec.md` at gate 0, `blueprint.md` at gate 1,
   `reports/qa-pilot.md` at gate 2: it contains the whole pilot lesson, rendered).
2. Numbers: gate 0: outcomes, chapters × lessons, steps target, component caps;
   gate 1: steps total vs target, lessons, components per type, **the pilot lessons and
   why** (the human's choice from spec `structure.pilot`, or yours); gate 3: what is created /
   updated, blockers, the codes_hash warning, the manual panel steps, and any ESCALATE
   lesson from reports/qa.md. Plus lint errors/warnings.
   Gate 0 also lists the files in `inputs/` and how each is used.
3. Decisions you took alone (from decisions.md) that the human may want to change.
4. The 3-5 riskiest points (top of the churn-risk table, open warnings).
5. How to answer: `/jcs:approve <gate> [note]`, or reply with changes. If the human
   replies with changes, apply them (spec-author or course-architect), lint, re-render,
   and present the same gate again.
Then stop and wait.

## Pilot and production
- **Which lessons are the pilot.** The human decides if they want to: spec
  `structure.pilot` (text like «درس اول و درس پروژه» or keys), or the gate-1 approval note
  (`pilot: c01/l03, c02/l01`). The course-architect maps the choice to lesson keys in
  blueprint `pilot`; with no choice it picks (default: the first lesson; add one risky
  lesson, e.g. the first code-heavy one, only if it teaches the style something the first
  cannot). If the approval note names a pilot, edit blueprint `pilot`, re-run
  `blueprint lint` and `render`, log it in decisions.md, then start the pilot. 1-3 lessons.
- Pilot: for each pilot lesson (in parallel): `CLI scaffold <key>`, then `lesson-writer`
  (text), then `component-builder` (components) and `media-designer` (SVGs, briefs, web
  previews); then lint/test every pilot lesson yourself, then `CLI report pilot` (it reads
  blueprint `pilot`; one page for all of them). At gate 2, the
  human's notes on voice, length or question style become course rules in decisions.md;
  every later writer reads them.
- Production: after gate 2, `CLI scaffold` each remaining (non-pilot) lesson, then spawn writers in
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
  (spec.yaml for `spec`, blueprint.yaml for `blueprint`, the pilot lesson for `pilot`).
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
  ids are kept); gate 3 must be approved again before any write.
