---
description: Approve a human gate (plan | pilot | publish) for the course in this folder, with an optional note. Plan and pilot can also be approved with an ordinary chat reply; publish only with this command.
argument-hint: "<plan|pilot|publish> [note]"
disable-model-invocation: true
---

The human approves a gate. Arguments: $ARGUMENTS
The first word is the gate (`plan`/طرح, `pilot`/نمونه, `publish`/انتشار; the old names
`spec` and `blueprint` mean `plan`); the rest is the note.

1. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" state approve <gate> --note "<note>" --path .`
   (it fails if the course is not at that gate; show the error in plain Persian and stop).
2. If the note asks for changes or states a preference, turn each point into a rule line
   in `.jcs/decisions.md` (`- YYYY-MM-DD gate <gate>: <rule in plain Persian>`). If a point applies to
   every course, propose a line for `knowledge/house-rules.md` in the plugin and ask
   before adding it.
   At gate `plan`, a note that names the sample lesson («درس نمونه درس ۳ باشه») sets the pilot
   lessons: map it to lesson keys, write them to blueprint `pilot`, run `blueprint lint`
   and `blueprint render`, and log `- YYYY-MM-DD gate plan: درس نمونه = …` in decisions.md.
3. Commit the workspace (`git add -A && git commit -m "jcs: gate <gate> approved"`).
4. Continue the pipeline as `/jcs:continue` would.
