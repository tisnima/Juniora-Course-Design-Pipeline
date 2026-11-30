---
description: Check whether juniora-content-mcp changed (tools, schemas, resources) against the plugin's snapshot, show the impact on skills/agents/CLI, and update the snapshot after review.
argument-hint: ""
---

Check the Juniora MCP for changes. Follow skill `jcs-maintenance` («When the MCP changes»).
CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`; work in the plugin repo, not a course.

1. Load every `mcp__juniora-content-mcp__*` tool schema (ToolSearch with
   `+juniora-content-mcp`, several queries until all are loaded) and write them to a
   scratch file as `{"<tool name>": {"description": "…", "inputSchema": {…}}, …}`.
2. `CLI mcp diff --from <file>` → added / removed / changed tools and the plugin files that
   mention each (impact).
3. Read the MCP resources (ListMcpResourcesTool / ReadMcpResourceTool for the
   juniora-content-mcp server), save each as `<NN>-<name>.md` like the files in
   `knowledge/mcp-resources/`, then `CLI mcp resources --dir <folder>`.
4. Report the differences and, for each, what in the plugin must change (payloads.py,
   guard hook, skills, mcp-gaps.yaml `when_fixed` lists). Ask before changing anything.
5. After the human agrees: apply the changes with tests, `CLI mcp accept --from <file>`,
   copy the new resources into `knowledge/mcp-resources/`, bump the version, CHANGELOG.
