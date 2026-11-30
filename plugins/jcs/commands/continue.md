---
description: Resume the jcs pipeline for the course in this folder (or the given folder) from its current stage.
argument-hint: "[course folder]"
---

Resume a Juniora course. Folder: "$ARGUMENTS" (if empty, the current directory).

1. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" status --path "<folder>"`.
   If there is no workspace, say so and suggest `/jcs:new`. If it prints `Stale:` or a
   gate marked ↺, the human reopened a gate: follow «Reopened gates» in `jcs-pipeline`.
2. Follow skill `jcs-pipeline` from the current stage: if it is a gate whose
   deliverable exists and is not approved, re-present the gate and stop. If a gate is
   approved, `state set-stage` to the next stage first (after gate 0 that is
   product-fit, then course-architect builds the blueprint up to gate 1). Otherwise run
   the next unfinished stage and continue until the next gate or until a stage that
   is not implemented yet in this plugin version (say which milestone adds it).
