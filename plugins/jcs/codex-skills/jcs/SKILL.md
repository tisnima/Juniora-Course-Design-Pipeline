---
name: jcs
description: Design, write, review, revise, analyze and publish Juniora courses. Use for Juniora Course Studio requests in Persian or English, including starting a course from a title or brief, continuing a course workspace, reviewing a gate and running lesson QA.
---

# Juniora Course Studio

Resolve the plugin root two directories above this skill's directory. Use that
absolute path wherever the shared instructions mention `CLAUDE_PLUGIN_ROOT`.
Run the shared CLI as `python "<plugin root>/cli/run.py"` with the workspace
arguments specified by the command. Keep course files in the course workspace.

Map the user's request to a command in `<plugin root>/commands/` and read its
Markdown file before acting. Start with `new.md` for a title, brief, input
folder or spec, `status.md` for progress, and `continue.md` to resume.
Other actions are approve, reopen, qa, publish, revise, analyze, retro,
refresh-catalog, mcp-changed and calibrate. Treat references to
`/jcs:<action>` as these same actions and use the user's input for
`$ARGUMENTS`. Explain gate decisions and accept explicit approvals in chat.

Load referenced skills from `skills/<name>/SKILL.md` and role instructions
from `agents/<name>.md` under the plugin root. Apply each role's tool limits,
inputs, checks and output contract when executing it yourself or delegating.
Use the command's stage transitions and stop at each human review gate.

Resolve the named Juniora MCP operation against the connected server's tool
list. Codex may expose hyphens as underscores. Keep the arguments unchanged.
Use the course workspace as the session directory for publishing so hook
events point to its state and ledger. Require trusted JCS hooks before
publishing. Only send an operation returned by a successful `sync next`
for that workspace after publish approval. Follow the publisher role through
`sync done` and read-back verification.
