---
name: sync-publish
description: >
  Publishing a Juniora course workspace to the site through juniora-content-mcp,
  deterministically: `jcs sync plan` (ordered create/update ops with exact payloads,
  blockers, manual panel steps), the publish gate, the publisher loop (`sync next` → MCP call →
  `sync done`), `sync verify` against fresh get-*-full reads, the ledger (local key →
  site id, hash, Rewind version), `sync link` for existing records, and export of a live
  course (`jcs export`) for revise mode. Use at sync-plan / apply-verify, for /jcs:publish,
  /jcs:revise, or any question about what is on the site versus local.
---

# Sync and publish

The CLI never talks to the site (OAuth-only MCP). It plans and checks; the `publisher`
agent makes the calls. Rules that never bend:
- **No write before the publish gate** (`sync next` refuses; the guard hook blocks too).
- The publisher sends the printed `arguments` unchanged; payload shapes live in
  `cli/jcs/payloads.py` (read from the live tool schemas, 2026-11-30).
- Every create makes a **disabled** record; nothing is deleted (MCP has no delete).

## Keys and the ledger
Local keys: `course`, `c01`, `c01/l02`, `c01/l02/s1`, `c01/l02/s1/s1-03`,
`comp:<type>:<slug>`. `.jcs/ledger.json` → `keys[key] = {id, model, hash, version}`.
A record whose payload hash equals the ledger hash is unchanged and skipped. An existing
site record (e.g. a course shell the team made) is linked with
`CLI sync link --key course --id 52`; the next plan updates it instead of creating one.

## Plan (stage sync-plan → the publish gate)
`CLI sync plan --path <ws>` (exit 1 while anything blocks):
- order: components first (the subsection embeds their tokens), then course → chapters
  (assignment) → lessons (assignment-item) → sections → steps (subsection);
- **blocked** ops: placeholders left (TODO, `[[IMAGE_PLACEHOLDER…]]`), a CC with more than
  one trap button (separator unconfirmed), chatbot `initial_message`, missing
  `meta.tagline` / `meta.description` for a new course, lint/test errors;
- `reports/sync-plan.md` (what changes, warnings: CC updates change `codes_hash` and void
  earlier submissions) and `reports/manual-steps.md` (enable records #9, web previews #3,
  judges #1, J-Box uploads #2, unsupported components, orphans).
Present the publish gate with: counts, blockers, warnings, and the manual steps. Stop.

## Apply and verify (after `/jcs:approve publish`)
Spawn `publisher` with the workspace path. It loops `sync next` → tool → `sync done`, then
`sync fetch-list` → get-*-full → `sync verify` (`reports/sync-verify.md`, SV-001 missing
remote copy, SV-002 difference, SV-003 sibling order). The site gives new records its own
running `order` numbers; only the relative order of siblings is checked. Differences are reported, never "fixed" by re-sending
blindly: find out why (server normalisation, a bug, a manual panel edit) first.
Hand `reports/manual-steps.md` to the human: it is their checklist in the panel.

## Export (revise mode)
Spawn `exporter` with the workspace path and the site course id: it loops
`CLI export next --course <id>` → read tools → saves raw JSON under `.jcs/export/raw/`, then
`CLI export build --course <id>`: content/, a structure-only blueprint.yaml, ledger keys
with site ids and hashes (so an immediate `sync plan` shows no change), `reports/export.md`
(EX-001 component missing on the site, EX-002 MCQ answers stored as an index list = the live
first-choice bug, EX-003 classic lesson page).

## Known site behaviour
- MCQ `data` is a JSON string per locale; the site stores `is_multiple` while the tool
  description says `is_multi`: payloads send both. `answers` must be a map (mcp-gaps #4).
- Embedded video tokens seen live: `%video.aparat_<id>%`, `%video.arvan_<uuid>%`.
- Updates apply to the live record at once and return a Rewind version (mcp-gaps #7).
