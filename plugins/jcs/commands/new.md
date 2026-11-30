---
description: Start a new Juniora course from an inputs folder (brief + any images, video, audio, documents), a brief file, a spec.yaml, or just a title, and run it to gate 0 (spec review).
argument-hint: "<inputs folder> | <brief.md|.txt> | <spec.yaml> | <course title in Persian>"
---

Start a new Juniora course with the jcs pipeline. Input: $ARGUMENTS

Follow skill `jcs-pipeline`. Concretely:

1. **Intake.** Decide what was given:
   - **a folder** → the inputs folder: everything in it is the human's material. In it,
     a `spec.yaml` makes the mode new-from-spec; otherwise the brief is `brief.md`, or the
     one other `.md`/`.txt` at its top level (new-from-brief). No text at all: ask for a
     brief or a title in one line and stop;
   - **a `.yaml`/`.yml` file** → new-from-spec;
   - **another existing text file** (`.md`, `.txt`, …) → new-from-brief. A `.docx`/PDF
     alone is not a brief: ask for a short brief, the document becomes an input;
   - **anything else** → new-from-title (text pasted into the message counts as a brief:
     it is saved as `inputs/brief.md`).
   Read the whole brief. The title is its first heading or «موضوع» line, or a short title
   you derive from the topic.
   If the input is empty: say they can prepare a folder first
   (`python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" inputs init "<folder>"` creates it with the
   guide and the brief template), or just type a title; then stop.
2. **Workspace.** Choose an ASCII slug (lowercase, hyphens) from the title. Create the
   workspace at `<current directory>/<slug>`; if the current directory is the jcs plugin
   repo itself, or the given inputs folder, use its parent folder. Run:
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" init "<folder>" --title "<title>"`, then copy
   what was given into `<folder>/inputs/` unchanged:
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" inputs add "<given folder or file>" --path "<folder>"`.
   For new-from-spec, also copy that spec over `<folder>/spec.yaml`.
   Then `... inputs scan --path "<folder>"` to see every file with its kind and duration.
3. `state set-stage spec`, then spawn the `spec-author` subagent with the workspace path
   and: the title/idea, or «the brief is `inputs/<name>`», or «complete spec.yaml, keep
   every value already set»; always «list every file of `inputs/` in spec `inputs`».
   Verify yourself that `spec lint` exits 0 (SPEC-026 warnings mean a file is not listed:
   fix them), then run
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" spec render "<folder>/spec.yaml"` (writes spec.md).
   If the brief asks for a different production order («ترتیب ساخت»), set it now with
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" state production --by … --order "…" --path "<folder>"`
   (skill `jcs-pipeline` → «Production order») and mention it at gate 0.
4. Commit the workspace (`git add -A && git commit -m "jcs: spec ready for gate 0"`
   inside the workspace repo; video/audio/zip in inputs/ are git-ignored on purpose).
5. Present gate 0 exactly as described in skill `jcs-pipeline` («Presenting a gate») and
   **stop**. Do not start the blueprint: it begins only after `/jcs:approve spec`.
