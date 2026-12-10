---
description: Revise an existing Juniora course (by site id or slug) with a change request; exports it, audits it with lint/test and Metabase, writes a change-spec, and runs to the plan gate.
argument-hint: "<course id | slug> \"<what should change>\""
---

Revise a live Juniora course. Input: $ARGUMENTS (first word: course id or slug; the rest:
the change request). Follow skills `course-revision` and `jcs-pipeline`.
CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`.

1. **Resolve the course.** A number is the site id; a slug: look it up in
   `${CLAUDE_PLUGIN_ROOT}/knowledge/catalog.snapshot.json` (if missing, refresh the catalog
   first as in `/jcs:refresh-catalog`). Empty request → ask for it in one line and stop.
2. **Workspace**: folder `<slug>-revise` next to the plugin repo (as `/jcs:new` does):
   `CLI init "<folder>" --mode revise --course-id <id> --title "<course title>"`. Write
   the request verbatim to `<folder>/inputs/brief.md` under «# درخواست اصلاح».
3. **Export** (`CLI state set-stage export`): spawn `exporter` with the folder and id.
   Check `reports/export.md` yourself.
4. **Audit** (`state set-stage audit`): spawn `analyst` (course slug, folder) for the
   Metabase cards; then `CLI report audit --path "<folder>"`.
5. **Change-spec** (`state set-stage change-spec`, then `spec`): spawn `spec-author` with
   «revise mode: fill meta from the exported course, the `revise` block from
   reports/audit.md and inputs/brief.md, smallest scope that answers the request».
   `CLI spec lint` clean → `CLI spec render`.
6. Go on to product-fit and the blueprint (skill `jcs-pipeline`). Put the scope of the
   change as the first plan-gate question in `.jcs/questions.yaml` («این‌ها رو عوض کنم و
   بقیه دست‌نخورده بمونه؟»), with the top 3 audit findings as its `why`. Render, commit
   the workspace, present the plan gate and **stop**.
