---
description: Start a new Juniora course from a title, an idea, or a spec file, and run it to gate 1 (blueprint).
argument-hint: "<course title in Persian> | <path/to/spec.yaml>"
---

Start a new Juniora course with the jcs pipeline. Input: $ARGUMENTS

Follow skill `jcs-pipeline`. Concretely:

1. **Intake.** If the input is a path to an existing YAML file, mode is new-from-spec;
   otherwise it is a title or idea (new-from-title). If the input is empty, ask for a title.
2. **Workspace.** Choose an ASCII slug (lowercase, hyphens) from the title. Create the
   workspace at `<current directory>/<slug>`; if the current directory is the jcs plugin
   repo itself, use its parent folder. Run:
   `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" init "<folder>" --title "<title>"`
   For new-from-spec, copy the given spec over `<folder>/spec.yaml` afterwards.
3. `state set-stage spec`, then spawn the `spec-author` subagent with the workspace path
   and the title/idea. Verify yourself that `spec lint` exits 0.
4. `state set-stage product-fit`, then spawn `course-architect` for the fit and the
   blueprint; `state set-stage blueprint`. Verify `blueprint lint` exits 0 and that
   `blueprint.md` exists.
5. Commit the workspace (`git add -A && git commit -m "jcs: blueprint ready for gate 1"`
   inside the workspace repo).
6. Present gate 1 exactly as described in skill `jcs-pipeline` («Presenting a gate») and stop.
