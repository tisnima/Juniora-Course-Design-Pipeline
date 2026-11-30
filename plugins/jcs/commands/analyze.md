---
description: Pull a course's real learner data from Metabase (churn points, blocker questions, funnel) and write reports/analytics.md, including how well the playbook predictions held.
argument-hint: "[course slug]"
---

Analyse the Juniora course in the current folder (or the slug given: $ARGUMENTS).
Follow skill `course-analytics`. Spawn the `analyst` subagent with the workspace path and
the course slug (from spec.yaml `meta.slug` when not given). Then show, in at most 10
lines: probable bugs (R11), hard questions (R8), strict regexes (R9), the
prediction-vs-reality numbers, and the path `reports/analytics.md`. If the course is in
stage `retro`, continue with `/jcs:retro`.
