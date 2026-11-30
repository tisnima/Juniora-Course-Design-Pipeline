---
description: Retro after a course is published (statistics of the review loop and gates, analytics, lessons learned, and proposed house rules applied only with the human's OK).
argument-hint: ""
---

Run the retro for the course in the current folder. Follow skill `jcs-maintenance` («Retro»).
CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`.

1. `CLI retro stats --path .` → reports/retro-stats.md. If the course is live and
   reports/analytics.md is missing or older than a week, run `/jcs:analyze` first.
2. Read reports/retro-stats.md, reports/analytics.md, reports/qa.md, `.jcs/decisions.md`
   and the gate notes in `.jcs/state.json`.
3. Write `reports/lessons-learned.md`: what worked, what the humans corrected (gate notes,
   reopens), the most frequent checklist items, prediction errors, and 3-7 concrete
   proposals, each one of: a house rule, a new lint rule, a checklist item, a critic
   prompt change, a playbook weight change.
4. Show the proposals to the human and ask which to adopt. Only for the adopted ones: add
   dated lines to `${CLAUDE_PLUGIN_ROOT}/knowledge/house-rules.md` (`- YYYY-MM-DD [retro <slug>] …`),
   or open the plugin change (lint rule + test) as skill `jcs-maintenance` says.
