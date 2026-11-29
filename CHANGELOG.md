# Changelog

## 0.1.0 (2026-11-29), M1 foundation
- Plugin `jcs` + marketplace `juniora`.
- CLI (`plugins/jcs/cli/run.py`): `init`, `state show|set-stage|approve`, `spec lint`
  (SPEC-001…023), `mcp snapshot|diff`, `catalog refresh`. Stdlib MCP client with
  1.3 s throttle, 429 backoff and clear 401 message.
- Hooks: PreToolUse guard (G1 MCQ answers map, G2 chatbot initial_message, G3 CC codes,
  G4 unknown tokens, G5 gate 3 in a workspace, G6 token slugs exist); PostToolUse ledger.
- Skills: juniora-mcp-guide, juniora-product, course-spec, comp-multi-choice
  (migrated from ~/.claude/skills/juniora-mcq-answers-format),
  comp-code-exercise-judge (migrated from python-project-judge-juniora).
- Knowledge: mcp-gaps.yaml (Mattermost thread items 1-10 + 5 found while building),
  catalog snapshot (21 tracks, 186 courses), 19 MCP resources, tool-name snapshot,
  characters.yaml, J-Kit tokens.json, house-rules.md, spec template.
- Tests: 80+ pytest cases; CI on Ubuntu and Windows.
