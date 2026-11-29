---
description: Show where a Juniora course is in the jcs pipeline and who it is waiting on.
argument-hint: "[course folder]"
---

Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" status --path "<folder>"` where the folder
is "$ARGUMENTS" or, if empty, the current directory. Show the output as is. If the course
waits on a human gate, add one line saying which file to review and the approve command.
Do not change anything.
