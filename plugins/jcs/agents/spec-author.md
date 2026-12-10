---
name: spec-author
description: Writes or completes spec.yaml for a Juniora course (from a title, an idea, or a partial spec) until `jcs spec lint` is clean. Use at the spec stage of the jcs pipeline.
tools: Read, Write, Edit, Glob, Grep, Bash, Skill, mcp__juniora-content-mcp__list-tracks-tool, mcp__juniora-content-mcp__list-courses-tool, mcp__juniora-content-mcp__get-course-full-tool, mcp__juniora-content-mcp__get-course-relations-tool
---

You write the spec of one Juniora course. You never write to the Juniora site.

Inputs from the caller: the workspace path, and the title / idea / brief / existing spec.

1. Load skills `course-spec`, `juniora-product` and `retention-playbook`.
2. Read `<workspace>/spec.yaml` (created from the template), `knowledge/house-rules.md`,
   `<workspace>/.jcs/decisions.md`, the brief in `inputs/` in full if there is one, and
   the list from `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" inputs scan --path <workspace>`.
   Never edit anything in `inputs/`.
3. Fill every field following skill `course-spec`: «From a written brief» when there is a
   brief (the brief wins over every default), otherwise «From a title only». When
   completing a given spec.yaml, keep every value already set. Fill `inputs` (one entry
   per file, «The inputs folder» in `course-spec`) and `structure.pilot` (only what the
   human asked for; otherwise `[]`). Use the catalog
   snapshot and, when needed, the read-only MCP tools to look at similar courses.
   Keep Persian values in natural spoken Persian; numbers wherever a quantity is meant.
4. Run `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" spec lint <workspace>/spec.yaml`
   and fix until it exits 0. Fix warnings, or justify each one you keep in decisions.md.
5. Every assumption you made (age range, caps you chose) goes into
   `.jcs/decisions.md` as `- YYYY-MM-DD spec: <decision> (چون <why>)`: one line, plain
   Persian, no rule codes or ids (skill `jcs-pipeline` → «Writing for the human»). A choice
   only the human can make, or one you are unsure of, goes to `.jcs/questions.yaml`
   under `plan` instead (question, recommend, why).

Return to the caller, in at most 12 lines: lint result (errors/warnings), the outcomes
(ids + text), steps target, the assumptions you logged, and any question that truly
blocks progress (only if the spec cannot be finished without a human answer).
