---
description: Run the critic review loop and course QA for the course in this folder (all lessons, or one), then write reports/qa.md.
argument-hint: "[c01/l02]"
---

Run QA for the Juniora course in the current folder. Argument (optional): one lesson key: $ARGUMENTS

Follow skill `qa-review` (and `jcs-pipeline` for the stage). CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`.

1. `CLI status --path .`; the course must have written lessons (pilot or later).
2. `CLI review status [lesson] --path .` and, for every lesson that is not PASS or
   ESCALATE, run the loop in skill `qa-review` until PASS or ESCALATE: `review new-round`,
   the listed critics as parallel subagents (`reviewer-pedagogy`, `reviewer-language`,
   `reviewer-accuracy`, `reviewer-engagement`, `learner-simulator`, and `cc-breaker` /
   `question-breaker` when listed), then `lesson-writer` / `component-builder` in fix mode,
   then `qa-arbiter` if needed. Lessons run in parallel; critics of one lesson in parallel.
3. Without an argument: `CLI lint --path .`, `CLI test --path .`, then `CLI report qa --path .`.
4. Commit the workspace (`git add -A && git commit -m "jcs: QA"`).
5. Report in at most 10 lines: PASS / ESCALATE per lesson, open blockers, and the path
   `reports/qa.md`. If the course stage is `review` or `course-qa` and everything passed,
   move on as `/jcs:continue` would (sync plan → publish gate).
