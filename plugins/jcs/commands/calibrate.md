---
description: Calibrate the critics on one lesson - plant known errors in a copy, run the critics blind, and measure their recall (target ≥ 80 %).
argument-hint: "<c01/l02>"
---

Calibrate the review critics on lesson $ARGUMENTS of the course in this folder.
Follow skill `qa-review` («Keeping critics honest»). CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`.

1. `CLI calibrate plant <lesson> --path .` → a copy of the workspace with planted errors
   (it prints the run folder; the answer key stays in it, never show it to a critic).
2. `CLI review new-round <lesson> --path <run folder>`, then spawn every listed critic in
   parallel on the RUN folder (round 1), exactly as in a real review.
3. `CLI calibrate score <run folder>` → recall per critic and calibration-report.md.
4. Report recall per critic. For a critic below 0.8, propose a sharper agent prompt or
   checklist wording (skill `jcs-maintenance`), and ask before changing the plugin.
