---
name: course-spec
description: >
  Write, complete, or check the spec.yaml of a Juniora course (spec-driven
  development): what every field means, how to turn only a course title into a
  full unambiguous spec, how to write a change-spec for revising an existing
  course, and how to run `jcs spec lint` until it is clean. Use at stage 1 of
  the pipeline, when the user gives a course title or idea, when spec lint
  fails, or when asked what a spec field means.
---

# Course spec

The spec is the single source of truth for a course. Everything downstream
(blueprint, lessons, QA thresholds) is checked against it. A spec is **done** when
`python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" spec lint spec.yaml` exits 0
(no errors; warnings must be either fixed or justified in `.jcs/decisions.md`).

- Template: `${CLAUDE_PLUGIN_ROOT}/templates/spec.yaml` (Persian comments).
  `cli/run.py init <folder> --title "…"` copies it into a new workspace.
- Field meanings and allowed values: `references/fields.md`.
- Lint rules SPEC-001…023 and the playbook rule behind each: `references/fields.md#lint-rules`.

## From a title only (new-from-title)

1. **Place it.** Read skill `juniora-product`. Pick `track_slug` and `level` from
   `knowledge/catalog.snapshot.json`; list courses in the same track and level and
   note overlaps. Leave `conversion` empty unless the human asked for a next course to
   be recommended (house rule: by default none is).
2. **Learner.** Copy the age range from the existing courses of the same track
   (read one course dump); if the track has none, use 9-13 and record it as an
   assumption in `.jcs/decisions.md`. Mobile-first. Write `motivation` as one
   concrete sentence.
3. **Outcomes (3-8).** Each one is «می‌تونه + observable verb + object», with the
   evidence type that will measure it. Never «آشنا بشه / بفهمه / بدونه».
4. **Structure and targets** from the retention playbook defaults already in the
   template: lessons of 10-15 min, sections of 4-8 steps, starter ≤ 40 steps,
   first-try 70-90%, no judge or problem in a starter.
5. **Narrative.** One theme, the learner's role («تو سازندهٔ … هستی»), a first-lesson
   hook that produces something visible within 2 minutes, character `auto`.
6. **Components caps** from the course type (e.g. starter: MCQ + CC, ≤1 interactive,
   no chatbot unless the topic is AI).
7. **Ask only blocking questions.** If something cannot be decided from the catalog,
   existing courses or defaults (e.g. the paid course to convert to does not exist),
   collect all such questions and ask them **once**, together. Otherwise decide,
   write the reason in `.jcs/decisions.md`, and move on.
8. Lint, fix, repeat until clean.

## From a written brief (new-from-brief)

The human wrote free text (any shape; `templates/brief.md` is the suggested one). It lives
verbatim in `<workspace>/inputs/` (usually `inputs/brief.md`) and is never edited.

1. **The brief wins.** Every statement in it becomes the matching spec field, keeping the
   human's wording in Persian values. Do not «improve» a choice the brief made, even if a
   default differs; if it breaks a playbook rule (e.g. 60 steps in a starter), keep it and
   flag it as a question for the plan gate instead of changing it.
2. **Vague → number, but say so.** «چند تا درس کوتاه» becomes a number; log it as
   `- YYYY-MM-DD spec: brief said «چند تا درس کوتاه» → 6 lessons × 12 min (why)`.
3. **Gaps** are filled exactly as in «From a title only», each logged in decisions.md as
   `- YYYY-MM-DD spec: (not in brief) <decision> (چون …)`. A gap that changes the course a lot
   (track, audience, size, final project) also becomes a plan-gate question in
   `.jcs/questions.yaml`, so the human decides it instead of reading about it.
4. Anything in the brief that has no spec field (tone notes, links, people to ask) goes
   into the closest free-text field, or else into decisions.md as
   `- YYYY-MM-DD spec: (brief note) …` so later agents read it. Nothing is dropped.
5. A brief that contradicts itself, or that sets no topic, is a blocking question.

## The inputs folder

Everything the human hands over is in `<workspace>/inputs/` (guide for humans:
`templates/course-inputs/README.md`). `CLI inputs scan --path <ws>` lists each file with its
kind, size and (with ffprobe) duration. Spec `inputs` must list **every** file (SPEC-026):

| kind | what you can do | `about` comes from |
|---|---|---|
| image, document (PDF), text, code, data | open and read it yourself | your own reading + the brief |
| video, audio, archive | you cannot see or hear it | the brief's «فایل‌هایی که گذاشتم» line; if there is none, write «(محتوا نامعلوم)» and put it in the gate-0 questions |

- `use`: `embed` only if the brief says it should appear in the course, or it obviously
  is course media (an intro video, a screenshot of the tool the course teaches); source
  books, notes and style examples are `reference`; the brief itself is `reference`.
  When unsure, choose `reference` and log it: embedding later is cheap, wrong media is not.
- `duration_sec` for embedded video/audio (from the scan). A video over 180 s is a warning
  (SPEC-028): suggest cutting it in decisions.md, never edit the file.
- `placement` only if the human gave one; the blueprint decides otherwise.
- `url` if the brief says it is already on J-Box/Aparat.
- Word/PowerPoint you cannot open: `reference`, and ask for a PDF at the plan gate if it matters.

## Pilot lessons

`structure.pilot` records the lessons the human wants built first and reviewed at the sample gate,
in their words («درس اول»، «درس پروژهٔ فصل ۲») or as keys (`c01/l03`). Fill it only from
the brief or the human; otherwise leave `[]` and the course-architect chooses.

## Revise mode (change-spec)

`meta.mode: revise`, and fill `revise`:
- `course_id` (from the catalog), `subtype` (fix | restructure | extend | microlearning-ize)
- `scope`: the exact chapters/lessons that may change (e.g. `c01/l02`)
- `frozen`: what must not change (slugs, ids, lesson order, …)
- `evidence`: Metabase card ids, step slugs, user feedback
- `hypothesis`: «اگه X رو عوض کنیم، Y بهتر می‌شه چون Z», with the metric in `acceptance`

Run the audit first (`/jcs:revise` does export → audit), then write the change-spec
from what the audit found.

## Never
- Leave `TODO` in a field (SPEC-014).
- Use a vague word without a number (SPEC-007): «جذاب، مناسب، چند تا، تا حدی…».
- Pick a character from another track (SPEC-015) or turn microlearning off (SPEC-022).
