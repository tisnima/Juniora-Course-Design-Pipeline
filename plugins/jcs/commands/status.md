---
description: Show where a Juniora course is in the jcs pipeline and who it is waiting on.
argument-hint: "[course folder]"
---

Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" status --path "<folder>"` where the folder
is "$ARGUMENTS" or, if empty, the current directory. Show the output as is. If the course
waits on a human gate, add one line in Persian saying which file to open and how to answer
(plan and pilot: a chat reply; publish: `/jcs:approve publish`).
Do not change anything.
