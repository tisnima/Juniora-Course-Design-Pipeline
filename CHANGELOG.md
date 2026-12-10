# Changelog

## Unreleased
- Guard G3 accepts typed `((answer))` blanks as well as `[[button]]` blanks in code-completion
  `codes` (issue #4); documented in the `comp-code-completion` skill.
- Plugin problems can be recorded in one step (issue #5): `jcs problem add|list|issue|link` keeps
  `.jcs/plugin-problems.yaml` (course folder or current folder), text is scrubbed of emails and
  tokens, `/jcs:report-problem` drafts a GitHub issue (existing-issue check, human's yes, `gh` or a
  prefilled `issues/new` link). The guard's block message points to it, `jcs-pipeline` invariant 8
  tells agents to record first, and `retro stats` lists entries without an issue.

## 0.12.1 (2026-12-10), first trial course (vibe-coding-playground, 4 lessons)
Findings from running a whole course through the three gates:
- `sync verify` no longer compares `order` numbers: the site gives new records its own running
  numbers, so verify checks only that siblings keep their local order (new SV-003).
- `blueprint lint` BP-025: a lesson goal that says «می‌سازی» while the learner only answers
  questions is flagged before the plan gate (three critics found it only in review).
- Pipeline: production is done only when the whole-course `lint` has no LC-003 (answer
  positions); parallel writers get every fact one lesson decides for another.
- Publish page and manual steps in plain Persian: places as «فصل ۱، درس ۲، زیربخش ۳», blocked
  items explained, lessons that ended review with open issues listed for the human,
  manual steps numbered in order, web preview step spelled out.
- Sample lesson report: no step ids, rule codes only in parentheses, plain counts.
- Plan page no longer claims the human chose the sample lesson.
- LL-002 no longer flags «میکروسکوپ»; `test` skips `web-previews/_specs`; new web preview
  template `guess-number`; qa-review skill shows the real `review status` syntax.
Also in this release (after 0.12.0):
- Preview follows the site: one blue progress bar per section (بخش); subsections (زیربخش)
  appear one by one with «ادامه»; «همه در یک صفحه» shows section headers. Question cards,
  completion pills, web code-completion and the web-preview bar look like the site.
- Preview uses the Dana font: copies installed Dana-FaNum files into the preview (private
  use only; `--no-font` to skip) and falls back to the installed names.
- `examples/component-demo`: one lesson with every component, for checking the preview.
- Trial track `agent-playground` (id 22): every course in it stays disabled. Manual steps
  say «فعال نکن» instead of the enable list.
  Disabled courses still show in Metabase, so playground data is excluded from evidence.

## 0.12.0 (2026-12-10), three gates, plain-Persian gate pages, phone preview
Feedback from the first trial (vibe-coding): the spec and blueprint pages were long, full of
English decision logs and internal codes, and the human could not tell what to approve;
lessons could only be read as raw Markdown.
- Three gates instead of four: `plan` (طرح دوره: spec + blueprint on one page, decided at
  stage blueprint), `pilot` (درس نمونه), `publish` (انتشار). The spec stage flows straight
  into the blueprint. Old names (`spec`, `blueprint`) and Persian names are aliases; old
  four-gate state files are migrated (`blueprint` approval becomes `plan`).
- Plan and pilot can be approved with an ordinary chat reply (`state approve --via chat`);
  the CLI refuses that for `publish`, which still needs `/jcs:approve publish`.
- Gate pages open with the questions only the human can answer (`.jcs/questions.yaml`, each
  with a recommendation and why) and how to answer; then one screen of summary in plain
  Persian (no R/SPEC/BP codes, no O1 or c01/l03, Persian digits, lessons as «فصل ۱، درس ۳»).
  The full tables moved to `reports/plan-details.md`; spec.md is a details file.
  The risk table drops rows whose only reason is «section start», true of every section.
- `jcs preview` / `/jcs:preview`: every written lesson as a 360 px phone page (J-Kit tokens,
  Figma lesson and question screens): one زیربخش per screen with progress bar, working MCQ,
  code-completion and completion questions with the right/wrong feedback, web previews in
  their frame, finished SVGs from media.md, yellow boxes for images not made yet. The folder
  is self-contained, so it can be published as one private page for a phone. `report pilot`
  builds it and the sample gate points to it first.
- Agents write decisions.md as one plain-Persian line per decision and put open choices in
  questions.yaml. House rule 2026-11-30 «four gates» replaced. Tests: 292.

## 0.11.0 (2026-12-10), Codex support, brand assets, MCQ answer keys
- Codex plugin support (`.codex-plugin`, `codex-skills`) next to Claude Code.
- Fix: healthy MCQs were reported as EX-002 and exported with the wrong answer. The site
  returns {"0": true} as [true]; export read `true` as index 1, and `sync verify` saw a
  difference. Both now use `payloads.mcq_correct`; only index lists ([2]) are EX-002.
  On web-1 this removes all 34 EX-002 findings.
- Fix: `export build` crashed when a field's Persian translation is null ({"fa": null}).
  Tests: 283.
- `jcs:new` offers brief, source folder, title and revision paths when called without
  arguments. New courses use a dedicated local Git repository.
- Regenerate J-Kit CSS with deployed supplemental tokens and raised buttons. Web
  previews use the Consolas stack and bundle the Hoosha SVG as their narrator.
- Juniora assets bundled in `plugins/jcs/assets/` (3.3 MB): logo lockups (fa / en / fa-en,
  green and dark), track characters, Inko (product-design, 8 moods + 3 views, light/dark;
  replaces the old PD SVG), site illustrations (SVG) and dotLottie animations.
  `characters.yaml` points at them (no Desktop paths) and lists the logo; a test checks
  every path exists. `docs/figma-export-list.fa.md` lists what to export from Figma by hand
  while the View-seat MCP quota is used up. Tests: 269.
- Fix: Windows machines whose code page is not UTF-8 (CI's cp1252, Persian cp1256).
  `jcs test` ran lesson code with `python -I`, which ignores PYTHONIOENCODING, so any
  Persian print() failed with UnicodeEncodeError (T-001), cascading into pilot/QA reports.
  Code and judges now run with `-X utf8`; hooks decode Claude Code's input as UTF-8;
  ffprobe output is read as UTF-8. CI fails on any implicit text encoding
  (PYTHONWARNDEFAULTENCODING + error::EncodingWarning). Tests: 268.
- README.md (install from GitHub, usage, troubleshooting) and CONTRIBUTING.md
  (dev setup, PR workflow, versioning) replace README.fa.md / CONTRIBUTING.fa.md so
  GitHub shows them.

## 0.10.0 (2026-11-30), M5 revise, analytics, maintenance
- `/jcs:revise <id|slug> "<request>"`: export → audit → change-spec → gate 0; skill
  course-revision (subtypes, scope/frozen, smallest change, keys keep site ids).
  `report audit` → reports/audit.md (EX-002 MCQ bug first, rule histogram, Metabase).
- `/jcs:analyze`, agent analyst, skill course-analytics: cards 2920 / 2917 / 2921 by course
  slug; `analytics import|report` maps rows to local keys, flags R11 / R8 / R9 and scores
  predictions (Spearman of churn risk vs real quit %, first-try error of the simulator).
- `/jcs:retro` + `retro stats`; `/jcs:calibrate` + `calibrate plant|score` (planted errors,
  recall per critic, target 0.8); `/jcs:mcp-changed` + `mcp diff --from`, `mcp accept`,
  `mcp resources` (no token); `/jcs:refresh-catalog`; skill jcs-maintenance.
- Skill evals in plugins/jcs/evals (5 cases; `claude plugin eval plugins/jcs`).
- CONTRIBUTING.fa.md is now the second author's guide. Tests: 266.

## 0.9.0 (2026-11-30), M4b export, sync, publish
- `payloads.py`: workspace → exact MCP payloads (schemas read live on 2026-11-30), stable
  local keys, `$ref:` parents, content hashes.
- `sync plan|next|done|link|fetch-list|verify`: ordered create/update ops (components
  first), blockers (placeholders, multi-trap CC, initial_message, missing course
  tagline/description, lint/test errors), reports/sync-plan.md and manual-steps.md;
  `sync next` refuses before gate 3; the ledger keeps key → id, hash, version; verify
  compares fresh get-*-full reads (SV-001/002).
- `export next|build`: live course → content/, structure blueprint, ledger (an immediate
  plan shows no change); EX-001 missing component, EX-002 MCQ answers stored as a list,
  EX-003 classic page.
- Agents publisher (the only writer) and exporter (read-only); skill sync-publish;
  `/jcs:publish`. Spec meta.tagline / meta.description. mcp-gaps: arvan video form,
  x-mcq-is-multiple. Tests: 257.

## 0.8.0 (2026-11-30), M4a review loop
- Critic agents: reviewer-pedagogy, reviewer-language, reviewer-accuracy,
  reviewer-engagement, learner-simulator (5 K-12 personas from juniora-skill),
  cc-breaker, question-breaker (MCQ + completion regex), qa-arbiter.
- `knowledge/qa-checklists.yaml`: PED, LANG, ACC, ENG, SIM, CCB, QB items with default
  severity, playbook rule and the rubric of each critic.
- Skill qa-review: blind critics in parallel, one YAML per critic per round under
  reviews/, writer responses (fixed/rejected), arbiter rulings, max 3 rounds.
- `review new-round|status|validate` (RV-001…003; verdicts NOT_STARTED, NEEDS_CRITICS,
  NEEDS_RESPONSES, NEEDS_ARBITER, NEXT_ROUND, PASS, ESCALATE).
- `report qa` → reports/qa.md (escalations first, review table, first-try < 50 %, lint/test,
  churn risk). Course-level lint LX-001…003. `/jcs:qa`. Writers have a fix mode.
  Tests: 246.

## 0.7.1 (2026-11-30), production order option
- `state production --by lesson|phase --order "web_preview, text, components+media"`:
  the default stays lesson by lesson, text then components + media; the human can change
  it any time (chat, brief «ترتیب ساخت», CLI). `status` prints the order in Persian.
  jcs-pipeline «Production order» maps phases to agents; a phase before `text` builds from
  the blueprint and the writer fits the text around it. Tests: 232.

## 0.7.0 (2026-11-30), Academy orthography
- The user's «دستور خطّ فارسی» material (فرهنگستان زبان و ادب فارسی) joins skill
  persian-style: verbatim rules in `references/academy/01…07`, the preferred-spelling list
  in `knowledge/persian/variants.tsv`, the original checker in `scripts/check_persian.py`.
- New lint rules (cli/jcs/persian.py): LL-012 hamza misspellings (error), LL-013 Academy
  preferred spelling (warning), LL-014 ezafe after silent «ه» is «هٔ» (warning), LL-015
  half-space after silent «ه» (warning), LL-016 stray/doubled half-space (error); LL-001
  also catches «ى» and Arabic-Indic digits.
- User decisions (house rules): ezafe «هٔ» over the live style guide's «ه‌ی»; tashdid
  only where ambiguous. The plugin's own Persian text, templates and fixtures now use «هٔ».
- Inputs guide is recognised by a marker line, so template edits do not turn old guides
  into inputs. Tests: 229.

## 0.6.1 (2026-11-30), no next course by default
- User decision: a course recommends no next course unless the spec asks for one.
  Spec `conversion` and blueprint `leads_to` are optional; SPEC-020 / BP-018 now only check
  that a named course exists. The closing lesson ends the arc without a CTA by default.
  spec.md / blueprint.md say «دوره‌ی بعدی: پیشنهاد نمی‌شه». House rule added. Tests: 223.

## 0.6.0 (2026-11-30), inputs folder, pilot choice, platform wording
- **Inputs folder.** Every course has `inputs/` for anything the human hands over (brief,
  spec, images, video, audio, documents, code, data), with a Persian guide
  (`templates/course-inputs/README.md`). `/jcs:new <folder>` copies it verbatim. CLI
  `inputs init|add|scan` (kind, size, duration via ffprobe). Heavy media is git-ignored.
- Spec `inputs:` lists every file (kind, use embed|reference|ignore, about, duration,
  placement, url). Lint SPEC-024…028; spec.md shows the files table. `existing_videos` retired.
- Blueprint `media.source` places an embedded input; BP-021 (embed input not placed),
  BP-022 (unknown source), BP-023 (audio in a lesson: embed form unconfirmed, new
  mcp-gaps `x-audio-embed`). Media types `image` and `audio`.
- **Pilot choice.** Spec `structure.pilot` (the human's words or keys), blueprint `pilot`
  (1-3 lesson keys, BP-024; default the first lesson), approval note `pilot: …` at gate 1.
  `report pilot` takes several lessons and defaults to the blueprint list.
- **Wording (user feedback).** Human-facing Persian says بخش/زیربخش, not گام. The lesson
  closer is `next_hook` («قلاب درس بعد»; courses are self-paced, «فردا» is flagged by
  BP-011; `tomorrow_hook` is still read). The next course shows as «وب‌آپ · سطح ۱ (web-1)».
  Recorded in house-rules.md. Tests: 221.

## 0.5.2 (2026-11-30), written brief as input
- `/jcs:new <brief.md|.txt>`: a free-text brief is saved verbatim as `brief.md` in the
  workspace; spec-author turns it into spec.yaml, the brief wins over every default, and
  every gap it filled is logged as «(not in brief)» so gate 0 shows it.
- `templates/brief.md`: fill-in brief in Persian (only «موضوع» is required).
- A given spec.yaml is completed without changing values already set. Tests: 198.

## 0.5.1 (2026-11-30), reopen a gate
- `/jcs:reopen <gate> <reason>` (human only) and `state reopen`: back to that gate's stage,
  revokes it and every later gate (↺ in status), logs the reason in decisions.md, deletes
  nothing. A deliverable written before the reopen is stale: `status` lists it and
  `state approve` refuses it until it is rewritten. The guard blocks site writes again.
- jcs-pipeline: «Reopened gates» (smallest change, later stages revised, not regenerated).
- CLI prints `error: …` (exit 2) instead of a traceback for state errors. Tests: 196.

## 0.5.0 (2026-11-30), M3b media and design
- `design css`: tokens.css generated from tokens.json (semantic light/dark, type scale, J-Kit buttons).
- Web-preview kit (17 templates, base.js, narrator.svg) ported from english in technology:
  no external fonts, J-Kit tokens, optional audio. `wp build` (HTML + zip) and `wp measure`
  (Playwright, optional: heights at 580/330/360 px, overflow, suggested iframe height).
- Skills: comp-web-preview, comp-chatbot, media (+ cross-platform compress_images.py),
  juniora-design-system. Agent: media-designer. Pilot and production use it. Tests: 189.

## 0.4.0 (2026-11-30), M3a lesson production
- Lesson format: lesson.yaml, one Markdown file per step (front matter), components/<slug>.yaml.
- `scaffold <c01/l01>`: lesson skeleton from the blueprint (never overwrites).
- `lint` (LS-001…012 structure/tokens, LL-001…011 Persian, LC-001…008 components).
- `test` (T-001 code blocks run, T-002/T-003 code-completion solution + no second arrangement
  + every trap matters, T-004 judge two-test rule, T-005 web preview static checks).
- `report pilot <lesson>`: gate-2 page with QA, risky steps and the rendered lesson.
- Skills: lesson-writing, persian-style (+ references from juniora-skill), scientific-accuracy,
  comp-code-completion, comp-other. Agents: lesson-writer, component-builder.
- Pipeline: pilot (gate 2) and parallel production stages. Tests: 165.

## 0.3.0 (2026-11-30), gate 0
- New human gate 0 `spec` (user decision): the pipeline stops after the spec and waits for
  `/jcs:approve spec` before building the blueprint. Gates 1-3 keep their numbers.
- `spec render` writes spec.md (one-page gate-0 view, incl. the decisions the agent took alone).
- Older workspaces get the spec gate added on load (unapproved; courses already past it continue).
- jcs-pipeline: the agent never runs `state approve` itself; only the human's /jcs:approve does.

## 0.2.0 (2026-11-29), M2 design
- OAuth-only access: the CLI no longer needs a token; `catalog import` builds the snapshot
  from list-tool responses saved by the agent.
- `blueprint lint` (BP-001…020, each tied to a playbook rule) and `blueprint render`
  (gate-1 view: lesson table, outcome→assessment matrix, top-10 churn-risk steps, nudges).
- `status`: stage line, gates, and who the course is waiting on.
- Skills: jcs-pipeline, course-design (+ blueprint format), retention-playbook (R1-R23 + evidence).
- Agents: spec-author, course-architect (read-only MCP tools).
- Commands: /jcs:new, /jcs:continue, /jcs:status, /jcs:approve (human only).
- Templates: blueprint.yaml. Tests: 113.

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
