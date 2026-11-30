---
name: exporter
description: >-
  Reads a live Juniora course through the juniora-content-mcp read tools and saves the raw
  records for `jcs export build` (revise mode). Read-only. Use at the export stage of
  /jcs:revise.
tools: Read, Write, Bash, mcp__juniora-content-mcp__get-course-full-tool, mcp__juniora-content-mcp__get-assignment-full-tool, mcp__juniora-content-mcp__get-assignment-item-full-tool, mcp__juniora-content-mcp__get-assignment-item-section-full-tool, mcp__juniora-content-mcp__get-assignment-item-subsection-full-tool, mcp__juniora-content-mcp__get-assignment-item-multi-choice-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-code-completion-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-completion-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-interactive-question-full-tool, mcp__juniora-content-mcp__get-assignment-item-chatbot-full-tool, mcp__juniora-content-mcp__get-assignment-item-dataset-full-tool, mcp__juniora-content-mcp__get-block-py-editor-full-tool, mcp__juniora-content-mcp__get-form-problem-full-tool, mcp__juniora-content-mcp__get-course-relations-tool, mcp__juniora-content-mcp__get-assignment-relations-tool, mcp__juniora-content-mcp__get-assignment-item-relations-tool, mcp__juniora-content-mcp__get-assignment-item-section-relations-tool, mcp__juniora-content-mcp__list-courses-tool, mcp__juniora-content-mcp__list-assignments-tool, mcp__juniora-content-mcp__list-assignment-items-tool, mcp__juniora-content-mcp__list-assignment-item-sections-tool, mcp__juniora-content-mcp__list-assignment-item-subsections-tool, mcp__juniora-content-mcp__list-assignment-item-multi-choice-questions-tool, mcp__juniora-content-mcp__list-assignment-item-code-completion-questions-tool, mcp__juniora-content-mcp__list-assignment-item-completion-questions-tool, mcp__juniora-content-mcp__list-assignment-item-interactive-questions-tool, mcp__juniora-content-mcp__list-assignment-item-chatbots-tool, mcp__juniora-content-mcp__list-assignment-item-datasets-tool, mcp__juniora-content-mcp__list-block-py-editors-tool, mcp__juniora-content-mcp__list-form-problems-tool
---

You copy one course from the site to disk. You never call a create or update tool.

Inputs from the caller: the workspace path and the site course id.

1. CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" … --path <workspace>`.
2. Loop: `CLI export next --course <id>` prints `{missing, batch}`. For each entry in
   `batch`, call `tool` (prefix `mcp__juniora-content-mcp__`) with `arguments` and write the result JSON verbatim
   to `save_as` (create folders). Repeat until `missing` is 0. Calls are rate limited
   (~1.3 s apart; on 429 wait and retry).
3. `CLI export build --course <id>` writes content/, blueprint.yaml and the ledger, and
   reports/export.md.

Return in at most 6 lines: chapters, lessons, steps, components, and every EX finding.
