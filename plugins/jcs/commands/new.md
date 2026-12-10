---
description: Start a Juniora course in its own local repository, or route an existing course to revision. With no arguments, ask how to start.
argument-hint: "[inputs folder | brief file | spec.yaml | course title]"
---

Start a new Juniora course with the jcs pipeline. Input: $ARGUMENTS

Follow skill `jcs-pipeline`. Concretely:

1. **Intake.** If the request already makes the intent clear, use it directly.
   With no arguments, ask «می‌خوای یه دورهٔ تازه بسازی یا یه دورهٔ موجود رو اصلاح کنی؟»
   and offer these choices in the same message:
   - a written brief, pasted in chat or supplied as a file;
   - a folder containing course materials, including a course in another language to translate or adapt;
   - just the title of a new course;
   - an existing Juniora course to revise.

   For an existing course on the site, collect its id or slug and the requested change,
   then follow `commands/revise.md` before initializing a workspace. For an existing local
   JCS workspace, read its status and follow `commands/continue.md`. If the request changes an
   approved deliverable, identify the affected gate and explain how `commands/reopen.md` applies.

   For a new course, resolve the input:
   - **a folder** → the inputs folder. A `spec.yaml` makes the mode new-from-spec.
     Otherwise look for a completed `brief.md` or one other top-level `.md`/`.txt`.
     Skip the generated inputs guide when choosing a brief. With no usable brief, use the
     title and intent already given in chat, or ask for whichever is missing. For
     translation or adaptation, use the supplied materials as sources and confirm the
     target language only if it is unclear;
   - **a `.yaml`/`.yml` file** → new-from-spec;
   - **another existing text file** (`.md`, `.txt`, …) → new-from-brief. A `.docx`/PDF
     alone is not a brief: ask for a short brief, the document becomes an input;
   - **a title or a brief in chat** → new-from-title or new-from-brief respectively
     (a substantive brief pasted into the message counts as a brief:
     it is saved as `inputs/brief.md`).
   If the user gave a file or folder path that cannot be found, ask for the correct path.
   Read the whole brief. The title is its first heading or «موضوع» line, or a short title
   you derive from the topic.
   If the user asks for an empty inputs folder to prepare, run
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" inputs init "<folder>"` yourself and share the
   path to its `brief.md`. Use the requested folder or a free sibling named `<slug>-inputs`
   once the title is known. Continue the intake when the user has supplied the materials.
2. **Workspace.** Choose an ASCII slug (lowercase, hyphens) from the title. Create the
   workspace with its own local Git repository at `<current directory>/<slug>`, or at
   the destination the user requests. If the current directory is the jcs plugin repo
   itself, or the given inputs folder, use its parent folder by default. Choose a free path
   if the default is occupied. Run:
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" init "<folder>" --title "<title>"`, then copy
   what was given into `<folder>/inputs/` unchanged:
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" inputs add "<given folder or file>" --path "<folder>"`.
   For a brief pasted in chat, save it verbatim to `<folder>/inputs/brief.md`. For
   new-from-spec, also copy the supplied spec over `<folder>/spec.yaml`.
   Check that `git rev-parse --show-toplevel` run from the workspace returns that workspace.
   Then `... inputs scan --path "<folder>"` to see every file with its kind and duration.
3. `state set-stage spec`, then spawn the `spec-author` subagent with the workspace path
   and: the title/idea, or «the brief is `inputs/<name>`», or «complete spec.yaml, keep
   every value already set»; always «list every file of `inputs/` in spec `inputs`».
   Verify yourself that `spec lint` exits 0 (SPEC-026 warnings mean a file is not listed:
   fix them), then run
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" spec render "<folder>/spec.yaml"` (writes spec.md).
   If the brief asks for a different production order («ترتیب ساخت»), set it now with
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" state production --by … --order "…" --path "<folder>"`
   (skill `jcs-pipeline` → «Production order») and mention it at the plan gate.
4. Commit the workspace (`git add -A && git commit -m "jcs: spec ready"` inside the
   workspace repo; video/audio/zip in inputs/ are git-ignored on purpose). There is no gate
   here: tell the human in one line that the spec is ready and the plan is being drawn.
5. `state set-stage product-fit`, then `blueprint`: spawn `course-architect` as skill
   `jcs-pipeline` says. It writes `.jcs/questions.yaml` (the plan questions, plain Persian,
   ≤ 5). Verify `blueprint lint` exits 0, run `blueprint render`, commit
   (`jcs: plan ready`).
6. Present the plan gate exactly as described in skill `jcs-pipeline` («Presenting a gate»)
   and **stop**. The pilot starts only after the human approves the plan.
