---
name: course-revision
description: >
  Revising an existing, live Juniora course with the jcs pipeline: export it through
  the MCP read tools, audit it (lint, test, Metabase churn points and blocker
  questions), write a change-spec (the `revise` block: subtype fix / restructure /
  extend / microlearning-ize, scope, frozen parts, evidence, hypothesis), then change
  as little as possible while keeping site ids, slugs and learner progress. Use for
  /jcs:revise, at the export / audit / change-spec stages, or when asked to fix,
  shorten, restructure or extend a course that is already on the site.
---

# Revising a live course

Stages (mode `revise`): intake → export → audit → change-spec → spec →
product-fit → blueprint (plan gate) → pilot (sample gate) → production → review → course-qa →
sync-plan (publish gate) → apply-verify → retro. Command: `/jcs:revise`.

## Export
`exporter` reads the course (relations → full records → components by slug) into
`.jcs/export/raw/`; `CLI export build --course <id>` writes content/, a structure-only
blueprint.yaml (titles, sections, steps, component slugs; no `teaches`/`assesses`) and the
ledger with every site id and hash, so `sync plan` at this moment shows **no change**.
That property is what makes a revision safe: from now on, only what you edit is sent.

## Audit (`CLI report audit`)
- EX-002 = an MCQ whose answers are stored as a list of indices (`[2]`): the site marks the
  FIRST choice correct for every student. Always in scope, whatever the request says.
  `[true]` or `[true, true]` in raw data is not this bug: it is how the site returns
  `{"0": true}` and `{"0": true, "1": true}`.
- lint/test findings on the live content (old courses predate the rules: expect many LL
  warnings; do not put cosmetic rewrites in scope unless asked).
- Metabase (`course-analytics`): steps losing ≥ 30 % (R11, probable bug), questions with
  first-try < 50 % (R8), strict completion regexes (R9), the top churn points.

## Change-spec
Fill spec.yaml from the export (meta: title, slug, track, level; structure from the
blueprint) and the `revise` block:
- `subtype`: `fix` (bugs and blockers in place), `restructure` (move/split/merge sections
  or lessons), `extend` (new lessons or chapters), `microlearning-ize` (classic lesson
  pages → sections of 4-8 subsections, R2/R3; pattern of Code-plus-3).
- `scope`: the exact lesson/step keys that change (`c01/l03`, `c02/l01/s2/s2-04`).
- `frozen`: what must not change (by default everything outside scope).
- `evidence`: audit lines and card numbers; `hypothesis`: «اگه X رو عوض کنیم، Y بهتر می‌شه چون Z»,
  with the metric and its current value.

## Smallest change
- Never rename a slug or change a key of something that stays: the ledger maps keys to
  site ids, and a new key means a new record (and lost learner progress on the old one).
- Changing a code-completion question changes `codes_hash` and voids earlier
  submissions: only when the question is wrong or blocking.
- Text fixes in place beat new subsections; new subsections go at the end of their section
  unless the order is the bug.
- Removing is not possible through MCP (`x-no-delete`): a removed step becomes an orphan in
  `reports/manual-steps.md` for the human to disable in the panel.
- The course-architect completes `teaches`/`assesses` for lessons in scope (and what they
  depend on) so blueprint lint and the critics can work; frozen lessons keep their
  exported shape.
- Pilot = the first changed lesson; review = changed lessons only.

## After publishing
Note the date in decisions.md. After 2-4 weeks run `/jcs:analyze` and compare the metric of
the hypothesis with its value in the audit; that comparison goes into `/jcs:retro`.
