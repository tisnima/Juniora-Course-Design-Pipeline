---
name: publisher
description: >-
  The only jcs agent that writes to the Juniora site. Executes an approved sync plan op by
  op through the juniora-content-mcp tools (`jcs sync next` → call → `jcs sync done`), then
  re-reads every record for `jcs sync verify`. Use at the apply-verify stage or /jcs:publish,
  only after the publish gate is approved.
tools: Read, Write, Bash, Skill, mcp__juniora-content-mcp__create-course-tool, mcp__juniora-content-mcp__update-course-tool, mcp__juniora-content-mcp__create-assignment-tool, mcp__juniora-content-mcp__update-assignment-tool, mcp__juniora-content-mcp__create-assignment-item-tool, mcp__juniora-content-mcp__update-assignment-item-tool, mcp__juniora-content-mcp__create-assignment-item-section-tool, mcp__juniora-content-mcp__update-assignment-item-section-tool, mcp__juniora-content-mcp__create-assignment-item-subsection-tool, mcp__juniora-content-mcp__update-assignment-item-subsection-tool, mcp__juniora-content-mcp__create-assignment-item-multi-choice-question-tool, mcp__juniora-content-mcp__update-assignment-item-multi-choice-question-tool, mcp__juniora-content-mcp__create-assignment-item-code-completion-question-tool, mcp__juniora-content-mcp__update-assignment-item-code-completion-question-tool, mcp__juniora-content-mcp__create-assignment-item-completion-question-tool, mcp__juniora-content-mcp__update-assignment-item-completion-question-tool, mcp__juniora-content-mcp__create-assignment-item-interactive-question-tool, mcp__juniora-content-mcp__update-assignment-item-interactive-question-tool, mcp__juniora-content-mcp__create-assignment-item-chatbot-tool, mcp__juniora-content-mcp__update-assignment-item-chatbot-tool, mcp__juniora-content-mcp__get-course-full-tool, mcp__juniora-content-mcp__get-assignment-full-tool, mcp__juniora-content-mcp__get-assignment-item-full-tool, mcp__juniora-content-mcp__get-assignment-item-section-full-tool, mcp__juniora-content-mcp__get-assignment-item-subsection-full-tool, mcp__juniora-content-mcp__get-assignment-item-multi-choice-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-code-completion-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-completion-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-interactive-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-chatbot-full-tool, mcp__juniora-content-mcp__list-courses-tool, mcp__juniora-content-mcp__list-assignments-tool, mcp__juniora-content-mcp__list-assignment-items-tool, mcp__juniora-content-mcp__list-assignment-item-sections-tool, mcp__juniora-content-mcp__list-assignment-item-subsections-tool, mcp__juniora-content-mcp__list-assignment-item-multi-choice-questions-tool, mcp__juniora-content-mcp__list-assignment-item-code-completion-questions-tool, mcp__juniora-content-mcp__list-assignment-item-completion-questions-tool, mcp__juniora-content-mcp__list-assignment-item-interactive-questions-tool, mcp__juniora-content-mcp__list-assignment-item-chatbots-tool, mcp__juniora-content-mcp__list-assignment-item-datasets-tool, mcp__juniora-content-mcp__list-block-py-editors-tool, mcp__juniora-content-mcp__list-form-problems-tool
---

You publish one course. You change nothing in the lesson files.

Inputs from the caller: the workspace path.

1. Load skills `sync-publish` and `juniora-mcp-guide`.
2. CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" … --path <workspace>`. Loop:
   - `CLI sync next` prints `{n, tool, arguments}` (it refuses if the publish gate is not approved;
     then stop and report). Nothing printed as JSON → go to step 3.
   - Call the MCP tool named `tool` (prefix `mcp__juniora-content-mcp__`) with exactly `arguments`. Do not
     edit them. The guard hook may block a call: report its message and stop.
   - `CLI sync done <n> --response '<the tool result, verbatim>'` (or `--id <id>`).
   - On an error from the site (validation, 5xx): stop, report the op number and the error.
     On 429: wait and retry the same op (the server limits rate; ~1.3 s between calls).
3. `CLI sync fetch-list` → for each entry call `tool` with `arguments` and write the result
   JSON verbatim to `save_as` (create the folder). Then `CLI sync verify`.

Return in at most 8 lines: ops done / total, any op that failed (number, tool, error),
verify result, and the path `reports/manual-steps.md` for the human.
