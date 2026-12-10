---
name: jcs-maintenance
description: >
  Keeping Juniora Course Studio itself healthy: house rules from human feedback, the
  retro after each course (/jcs:retro, lessons-learned, proposals), reacting when
  juniora-content-mcp changes (/jcs:mcp-changed, mcp-gaps.yaml when_fixed), critic
  calibration (/jcs:calibrate), skill evals (`claude plugin eval`), refreshing the
  catalog and the Figma design tokens, versioning (semver, CHANGELOG, the four version
  files) and the change routine for the second author. Use when changing the plugin,
  after a course ships, when the MCP or J-Kit changes, or when a rule keeps failing.
---

# Maintaining the plugin

Repo: the `Pipeline` folder (marketplace `juniora`, plugin `plugins/jcs`). Every change:
branch → change + test → `python -m pytest` green → version bump in the four files
(plugin.json, marketplace.json, pyproject.toml, cli/jcs/__init__.py; a test checks) →
CHANGELOG → commit → PR for the other author. Then everyone updates with
`claude plugin marketplace update juniora` and `claude plugin update jcs@juniora`.
Semver: patch = wording or a rule fix; minor = new skill, command, rule or CLI action;
major = a change to the spec.yaml or workspace format (write a migration in
`workspace.load_state` or the reader, with a test).

## House rules
Every human correction (gate notes, reopen reasons, site review, Mattermost) becomes a dated
line in `knowledge/house-rules.md`: `- YYYY-MM-DD [source] rule`. House rules beat skills.
When one is mechanical, turn it into a lint rule with a good and a bad fixture, then keep the
house-rule line pointing to the rule id.

## Retro (`/jcs:retro`)
`CLI retro stats` counts issues per checklist item, rounds, rejections, dismissals, reopens.
Patterns to act on:
- the same checklist item in ≥ 3 lessons → a writer-skill rule or a lint rule;
- many dismissals of one critic's issues → that critic's prompt over-reports;
- issues humans raised at gates that no critic raised → a missing checklist item;
- prediction errors (analytics) → playbook weights in `blueprint.churn_risk` or the
  learner-simulator prompt.
Adopt nothing without the human's OK.
`retro stats` also lists plugin problems (`CLI problem add`) that have no GitHub issue yet;
each one is either turned into an issue with `/jcs:report-problem` or marked resolved
(`CLI problem link <id> --status resolved`).

## When the MCP changes (`/jcs:mcp-changed`)
`mcp diff --from <tools.json>` and `mcp resources --dir <saved>`; for each change:
payload shapes in `cli/jcs/payloads.py`, the guard in `hooks/guard_mcp_write.py`, agent
tool lists (a test checks they exist), `juniora-mcp-guide`, and every `knowledge/mcp-gaps.yaml`
entry whose `verify_fixed_by` now holds: set `status: fixed` and do its `when_fixed` list.
Then `mcp accept`.

## Critic calibration (`/jcs:calibrate`)
Run it on a real lesson after changing a critic prompt or checklist, and once per course.
Recall < 0.8 for a critic → sharpen its agent prompt (what to look for, where) or its
checklist wording; re-run.

## Skill evals
Cases in `plugins/jcs/evals/<case>/prompt.md` + `graders/*.md`. Run
`claude plugin eval plugins/jcs` (add `--runs 1` for a quick check; it costs model calls).
Add a case whenever a skill once failed to trigger or gave a wrong answer.

## Catalog and design tokens
`/jcs:refresh-catalog` before planning a course in a track that changed. J-Kit: the Figma
View seat has a tiny MCP quota; re-read only changed nodes (ids in tokens.json
`source.nodes`), update tokens.json, `CLI design css`, run the tests.
