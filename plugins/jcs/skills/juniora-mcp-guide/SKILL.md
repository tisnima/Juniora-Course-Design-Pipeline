---
name: juniora-mcp-guide
description: >
  How to read and write Juniora content safely through the juniora-content-mcp
  server: real tool names, payload shapes, write order, rate limits, live-update
  and revision behaviour, records created disabled, no deletes, and the registry
  of known MCP gaps and bugs (knowledge/mcp-gaps.yaml, from the Mattermost
  Product Feedback thread). Use before ANY call to a juniora-content-mcp create/
  update/get/list tool, when a write fails or the site shows something different
  from what was sent, when asked "what is wrong with / missing from the MCP", or
  when the MCP server changed.
---

# juniora-content-mcp guide

Plugin root below is `${CLAUDE_PLUGIN_ROOT}` (= `plugins/jcs` in the repo).

## Ground rules (never break these)

1. **Updates are LIVE.** Every `update-*-tool` call changes the record students see
   right now and returns a Rewind `version`. (The tool descriptions say "draft
   revision"; the server instructions and real behaviour say live. Trust live.
   See gap #7.) Only top-level records (track, course, assignment, assignment_item)
   can be rolled back, and only by staff in the revisions panel.
2. **No deletes.** Never create throwaway records on the live site. Try courses built with
   the jcs agents in hidden track 22 (`agent-playground`); every course there stays
   disabled (house rule 2026-12-10, guard G7). Disabled = hidden from learners, but on the
   site, visible to admins (also on a phone) and counted in Metabase.
3. **New records are DISABLED** and the MCP cannot enable them (gap #9). Enabling is
   a manual step in the staff panel; list it in `reports/manual-steps.md`.
4. **Inside a course workspace, write only after the publish gate.** The PreToolUse hook
   (`hooks/guard_mcp_write.py`) blocks writes when `.jcs/state.json` has no approved
   `publish` gate. Do not try to get around it; run `/jcs:publish`.
5. **Read the model reference before writing a model.** The 19 server resources are
   mirrored in `knowledge/mcp-resources/` (see `index.json` for URI → file).

## Tool names

Every model has five tools, kebab-case, ending in `-tool`:
`list-<models>-tool`, `get-<model>-full-tool`, `get-<model>-relations-tool`,
`create-<model>-tool`, `update-<model>-tool`. Plus `validate-persian-style-tool`.

Models: `track`, `course`, `assignment` (فصل), `assignment-item` (درس/تمرین),
`assignment-item-section` (صفحه), `assignment-item-subsection` (زیربخش),
`assignment-item-multi-choice-question`, `assignment-item-code-completion-question`,
`assignment-item-completion-question`, `assignment-item-interactive-question`,
`assignment-item-dataset`, `assignment-item-chatbot`, `block-py-editor`, `problem`,
`form-problem`. In Claude Code they appear as
`mcp__juniora-content-mcp__<tool-name>`. Full list: `knowledge/mcp-tools.snapshot.json`.

**Web Preview has no tools** (gap #3). J-Box / J-Folder have no tools (gap #2).

## Payload shapes that bite

- **Translatable fields** (`title`, `description`, `data`, `instructions`, …) are
  objects keyed by locale: `{"fa": "..."}`. `fa` is required where the field is.
- **Multi-choice `data`**: `{"fa": "<JSON string>"}` where the string decodes to
  `{"is_multi": false, "choices": [...], "answers": {"2": true}}`.
  `answers` is a **map**, never a list (gap #4). Use skill `comp-multi-choice`.
- **Code-completion `codes`**: a JSON-encoded **object string** mapping file name to
  code with `[[blank]]` markers, e.g. `{"main.py": "[[print]](\"سلام\")"}`.
  `codes_hash` is required; changing it invalidates earlier submissions, so on
  revise keep it unless the code really changed.
- **Chatbot**: never send `initial_message` (SQL error). Put the greeting in
  `instructions`.
- **Subsection body** (`description.fa`) is Markdown. Embed components with a token
  on its own line, blank line before and after: `%multi_choice_question_<slug>%`,
  `%code_completion_question_<slug>%`, `%completion_question_<slug>%`,
  `%interactive_question_<slug>%`, `%dataset_<slug>%`, `%chatbot_<slug>%`,
  `%blockpy_<slug>%`, `%form_<slug>%`, `%web_preview_<slug>%`. A question token is
  the LAST element of its subsection.

## Write order (sync apply)

1. Components first (MCQ, CC, completion, interactive, dataset, chatbot, blockpy,
   form, problem), so every token resolves.
2. Structure: course → assignment → assignment_item → section.
3. Subsections last (their bodies contain the tokens).
4. Re-read everything with `get-*-full-tool` and compare to local (sync verify).
5. Manual steps: uploads (gaps #1, #2), web previews (#3), enabling (#9).

The PostToolUse hook appends `{op, model, id, slug, version}` to `.jcs/ledger.json`
after every write. Use the ledger to decide create vs update; never create a
second record for a slug that is already in the ledger.

## Who talks to the server

**All reads and writes go through Claude's own MCP tools** (`mcp__juniora-content-mcp__*`).
The server is connected with OAuth; there is no API token (decided 2026-11-29).
The hooks guard and log those calls. The CLI never calls the server; it works on
local files only. To refresh a snapshot, call the MCP list tool yourself, save the
raw JSON response to a file, and let the CLI import it:

```bash
# after saving list-tracks-tool and list-courses-tool responses (all pages)
python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" catalog import tracks.json courses-p1.json courses-p2.json
```

Rate limit: about one request per 1.3 s; HTTP 429 when pushed. Call juniora tools
one at a time, never in parallel batches. If a call fails with a connection error,
check with a `get-…-full-tool` whether it was applied before retrying a create.
(`cli/jcs/mcp_client.py` is kept for a future token, but nothing depends on it.)

## Known gaps

`knowledge/mcp-gaps.yaml` is the registry. For each gap it records priority,
status, workaround, the manual step for `manual-steps.md`, and what to change
when it is fixed. When asked to explain MCP weaknesses, read that file and
answer from it (cite the gap id and the thread link). Priorities agreed on
2026-11-25: high #1, #4; medium-high #2, #3; medium-low #7, #9; low #5, #6, #8.

## When the MCP changes

Run `/jcs:mcp-changed` (or `cli/run.py mcp diff`). For every added tool or
parameter, check `verify_fixed_by` in `mcp-gaps.yaml`; if a gap is fixed, set
`status: fixed`, do its `when_fixed` list, then `cli/run.py mcp snapshot` and commit.
