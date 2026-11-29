---
description: Resume the jcs pipeline for the course in this folder (or the given folder) from its current stage.
argument-hint: "[course folder]"
---

Resume a Juniora course. Folder: "$ARGUMENTS" (if empty, the current directory).

1. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" status --path "<folder>"`.
   If there is no workspace, say so and suggest `/jcs:new`.
2. Follow skill `jcs-pipeline` from the current stage: if it is a gate whose
   deliverable exists and is not approved, re-present the gate and stop; otherwise run
   the next unfinished stage and continue until the next gate or until a stage that
   is not implemented yet in this plugin version (say which milestone adds it).
