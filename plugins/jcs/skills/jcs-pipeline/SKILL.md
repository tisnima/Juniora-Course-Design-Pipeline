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
| intake | you | mode decided: new-from-title, new-from-brief (text file saved verbatim as brief.md), new-from-spec, or revise (course id given) |
| export, audit, change-spec (revise only) | M4 | available from milestone M4 |
| spec | subagent `spec-author` | `CLI spec lint spec.yaml` exits 0 and `CLI spec render spec.yaml` wrote spec.md → **gate 0** |
| product-fit | subagent `course-architect` | `blueprint.yaml` has a complete `fit` block |
| blueprint | subagent `course-architect` | `CLI blueprint lint` exits 0 and `CLI blueprint render` wrote blueprint.md → **gate 1** |
| pilot | subagents `lesson-writer`, then `component-builder` and `media-designer` (parallel) for the FIRST lesson only | `CLI lint --lesson c01/l01` and `CLI test --lesson c01/l01` have no errors and `CLI report pilot c01/l01` wrote reports/qa-pilot.md → **gate 2** |
| production | one `lesson-writer` + one `component-builder` per remaining lesson, in parallel (background) | every lesson lint/test clean |
| review … retro | M4-M5 | not available yet: tell the user which milestone adds it |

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
   gate 1: steps total vs target, lessons, components per type. Plus lint errors/warnings.
3. Decisions you took alone (from decisions.md) that the human may want to change.
4. The 3-5 riskiest points (top of the churn-risk table, open warnings).
5. How to answer: `/jcs:approve <gate> [note]`, or reply with changes. If the human
   replies with changes, apply them (spec-author or course-architect), lint, re-render,
   and present the same gate again.
Then stop and wait.

## Pilot and production
- Pilot: `CLI scaffold c01/l01`, then `lesson-writer` (text), then `component-builder`
  (components) and `media-designer` (SVGs, briefs, web previews), then lint/test yourself, then `CLI report pilot c01/l01`. At gate 2, the
  human's notes on voice, length or question style become course rules in decisions.md;
  every later writer reads them.
- Production: after gate 2, `CLI scaffold` each remaining lesson, then spawn writers in
  parallel (one per lesson, background), then component-builders and media-designers. Lessons are separate
  folders, so parallel writers never touch the same file. Verify each lesson with lint and
  test before marking production done.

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
