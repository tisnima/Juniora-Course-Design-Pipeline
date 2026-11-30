---
description: Reopen a human gate (spec | blueprint | pilot | publish) that was already approved, to change that decision; revokes it and every later gate.
argument-hint: "<spec|blueprint|pilot|publish> <reason / what should change>"
disable-model-invocation: true
---

The human reopens a gate. Arguments: $ARGUMENTS
The first word is the gate; the rest is the reason (what should change).
If the reason is empty, ask for it in one line and stop.

1. Commit any pending work in the workspace first
   (`git add -A && git commit -m "jcs: before reopening <gate>"`, skip if clean), so the
   old decision stays recoverable.
2. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" state reopen <gate> --note "<reason>" --path .`
   (it fails if the course has not reached that gate yet; show the error and stop).
3. Commit (`git commit -am "jcs: gate <gate> reopened"` after `git add -A`).
4. Tell the human in 4-6 lines: back at which stage, which gates were revoked, which
   files were built on the old decision (from the CLI output), and that nothing was
   deleted and nothing on the site changed.
5. Apply the change as skill `jcs-pipeline` → «Reopened gates» says: smallest edit to the
   gate's own file, lint, re-render the deliverable, then present the same gate again
   and stop. Do not approve it yourself.
