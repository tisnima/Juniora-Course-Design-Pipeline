---
description: Record a problem in the plugin itself (a wrong guard block, a wrong lint rule, a missing skill rule), or turn recorded problems into GitHub issues after the human agrees. Works inside and outside a course folder.
argument-hint: "[what happened | list | issue <number>]"
---

CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py"`. The log is `.jcs/plugin-problems.yaml` (course
folder, or the current folder when there is no course). Nothing goes to GitHub without the
human's yes. Never put names, learner data, emails or tokens in an entry.

**Record (default; "$ARGUMENTS" describes the problem).** Run
`CLI problem add --component <hook|lint-rule|skill|agent|command|cli|other> --what "…"
--expected "…" --steps "…" --workaround "…" --path .` using what happened in this session.
Say the entry number in one line, then go back to the course work. Do not stop to file it.

**List ("list").** `CLI problem list --open --path .`.

**Turn an entry into an issue ("issue <number>", or when the human says to file it).**
1. `CLI problem issue <number> --path .` shows the draft and the search command.
2. Run the search (`gh issue list --repo … --search …`) if `gh` is installed. If an issue
   already covers it, `CLI problem link <number> --issue <its number> --path .` and stop.
3. Show the human the title and body. Ask: file this as a GitHub issue? Only after a clear yes:
   - `gh` installed and signed in (`gh auth status`): `gh issue create --repo … --title … --body …`.
   - otherwise give them the prefilled `issues/new` link from the draft; no token needed.
4. `CLI problem link <number> --issue <number or url> --path .`.
