---
description: Publish the course in this folder to the Juniora site (sync plan → publish gate → apply → verify → manual steps).
argument-hint: ""
---

Publish the Juniora course in the current folder. Follow skill `sync-publish`.
CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`.

1. `CLI status --path .`. If the publish gate is not approved:
   `CLI sync plan --path .`, present the publish gate as skill `jcs-pipeline` says (counts,
   blockers, warnings, `reports/manual-steps.md`) and **stop**. The human answers with
   `/jcs:approve publish` or with changes.
2. If the publish gate is approved: if the plan is older than the last change to content/, run
   `CLI sync plan` again and, if it differs, stop and present the publish gate again
   (`/jcs:reopen publish "…"` is the human's tool for that).
3. Spawn the `publisher` subagent with the workspace path. When it returns, check
   `reports/sync-verify.md` yourself.
4. Commit the workspace (`git add -A && git commit -m "jcs: published"`), then
   `CLI state set-stage retro --path .` if every op is done and verify is clean.
5. Report in at most 8 lines of plain Persian: what was created/updated, verify result, and the manual
   steps the human must do now in the panel (from `reports/manual-steps.md`).
