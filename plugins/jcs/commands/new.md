---
description: Start a new Juniora course from a title, an idea, a written brief (text/Markdown file), or a spec.yaml, and run it to gate 0 (spec review).
argument-hint: "<course title in Persian> | <path/to/brief.md|.txt> | <path/to/spec.yaml>"
---

Start a new Juniora course with the jcs pipeline. Input: $ARGUMENTS

Follow skill `jcs-pipeline`. Concretely:

1. **Intake.** Decide the mode from the input:
   - a path to an existing `.yaml`/`.yml` file → new-from-spec;
   - a path to any other existing text file (`.md`, `.txt`, …) → new-from-brief: read the
     WHOLE file; the title is its first heading or «موضوع» line (or a short title you
     derive from the topic). A `.docx`/PDF: ask the human to save it as text or paste it;
   - anything else → new-from-title (a title or idea typed inline; text pasted into the
     message counts as a brief).
   If the input is empty, ask for a title or a brief file (`templates/brief.md` is the
   fill-in template) and stop.
2. **Workspace.** Choose an ASCII slug (lowercase, hyphens) from the title. Create the
   workspace at `<current directory>/<slug>`; if the current directory is the jcs plugin
   repo itself, use its parent folder. Run:
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" init "<folder>" --title "<title>"`
   For new-from-spec, copy the given spec over `<folder>/spec.yaml` afterwards.
   For new-from-brief, copy the file unchanged to `<folder>/brief.md` (pasted text: write
   it there verbatim).
3. `state set-stage spec`, then spawn the `spec-author` subagent with the workspace path
   and the title/idea, or «the brief is `<folder>/brief.md`», or «complete the given
   spec.yaml, keep every value already set». Verify yourself that `spec lint` exits 0, then run
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" spec render "<folder>/spec.yaml"` (writes spec.md).
4. Commit the workspace (`git add -A && git commit -m "jcs: spec ready for gate 0"`
   inside the workspace repo).
5. Present gate 0 exactly as described in skill `jcs-pipeline` («Presenting a gate») and
   **stop**. Do not start the blueprint: it begins only after `/jcs:approve spec`.
