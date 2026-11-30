---
description: Refresh the plugin's snapshot of Juniora tracks and courses from the live MCP list tools.
argument-hint: ""
---

Refresh `knowledge/catalog.snapshot.json`. CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`.

1. Call `list-tracks-tool` (limit 100) and save the result verbatim to a scratch file.
2. Call `list-courses-tool` with limit 100 and offset 0, 100, 200 … until a page returns
   fewer than 100; save each page verbatim. One call at a time (rate limit ~1.3 s).
3. `CLI catalog import tracks.json courses-p1.json courses-p2.json …`
4. Report the counts (tracks, courses) and what is new since the old snapshot
   (`git diff --stat` on the snapshot). Commit it in the plugin repo only if the human asks.
