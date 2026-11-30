---
description: Approve a human gate (spec | blueprint | pilot | publish) for the course in this folder, with an optional note.
argument-hint: "<spec|blueprint|pilot|publish> [note]"
disable-model-invocation: true
---

The human approves a gate. Arguments: $ARGUMENTS
The first word is the gate; the rest is the note.

1. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" state approve <gate> --note "<note>" --path .`
   (it fails if the course is not at that gate; show the error and stop).
2. If the note asks for changes or states a preference, turn each point into a rule line
   in `.jcs/decisions.md` (`- YYYY-MM-DD gate <gate>: <rule>`). If a point applies to
   every course, propose a line for `knowledge/house-rules.md` in the plugin and ask
   before adding it.
   At gate `blueprint`, a note containing `pilot: <keys or description>` sets the pilot
   lessons: map it to lesson keys, write them to blueprint `pilot`, run `blueprint lint`
   and `blueprint render`, and log `- YYYY-MM-DD gate blueprint: pilot = …` in decisions.md.
3. Commit the workspace (`git add -A && git commit -m "jcs: gate <gate> approved"`).
4. Continue the pipeline as `/jcs:continue` would.
