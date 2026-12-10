# blueprint.yaml format

Template: `${CLAUDE_PLUGIN_ROOT}/templates/blueprint.yaml`. Lint:
`cli/run.py blueprint lint blueprint.yaml` (reads `spec.yaml` next to it).
Render for the plan gate: `cli/run.py blueprint render blueprint.yaml` → `blueprint.md`.

```yaml
blueprint_version: 1
course: {slug, title, track_slug}            # copy from spec.meta
fit:
  position: "where it sits in the track"     # required
  overlaps: [{course_slug, note}]            # from the catalog; empty list if none
  prerequisites: [course_slug]
  leads_to: ""                               # optional; only if spec conversion names a course
  nudges: [{day: 1, channel: bale|sms|push, text}]   # days 1-3 (R16)
narrative: {arc, learner_role, final_project}
pilot: [c01/l01]                             # lessons built first for the sample gate (1-3); default: the first lesson
concepts:                                    # glossary, in teaching order
  - {id: print, fa: "دستور print"}
chapters:
  - id: c01                                  # c01, c02, …
    title: "…"
    lessons:
      - id: l01                              # l01, l02, … (per chapter)
        title: "…"
        kind: lesson | exercise | project
        minutes: 12                          # one session, 10-15 (R15)
        goal: "تو این درس می‌سازی …"          # one sentence, no syllabus (R6)
        next_hook: "درس بعد …"             # every lesson except the last (R15); never «فردا»
        sections:
          - id: s1                           # s1, s2, … (per lesson)
            title: "…"
            opener: action | image | question | story | text   # not text (R1)
            closer_hook: "…"                 # every section except the lesson's last (R1)
            steps:                           # 4-8 per section (R2); one step = one subsection
              - id: s1-01
                title: "…"
                teaches: [print]             # concept ids introduced/used here
                media: {type: svg|diagram|illustration|image|gif|video|audio|external_game,
                        duration_sec: 80, brief: "…",
                        source: inputs/intro.mp4}   # optional; source = a spec input with use: embed
                component:                   # optional; ends the step (last element)
                  type: multi_choice | code_completion | completion | interactive |
                        chatbot | web_preview | dataset | blockpy | problem | form
                  slug: cu-st-l01-print-quotes   # unique in the course, a-z0-9 - _
                  assesses: [print]          # required for questions; taught at or before this step
                  outcome: O1                # spec outcome id
```

## Rules (BP-001 … BP-023)

| id | severity | rule | playbook |
|---|---|---|---|
| BP-001 | error | required field missing or wrong type | |
| BP-002 | error | duplicate or malformed id/slug | |
| BP-003 | error > cap / warning < 4 | section length | R2 |
| BP-004 | error (starter > 40) / warning (off target ± tolerance) | step budget | R17 |
| BP-005 | warning | lesson minutes outside session target | R15 |
| BP-006 | error | a spec outcome is never assessed, or unknown outcome used | R22 |
| BP-007 | error | question assesses a concept before it is taught | R19, R22 |
| BP-008 | error | component count above `spec.components.max` | |
| BP-009 | error | problem or external game in the first 10% of steps | R4 |
| BP-010 | error | video opens a section, or > 90 s in first 10%, > 180 s elsewhere | R5 |
| BP-011 | warning | missing closer hook / next-lesson hook (or one that says «فردا»), or `opener: text` | R1, R15 |
| BP-012 | warning | more new concepts in a lesson than `targets.new_concepts_per_lesson_max` | |
| BP-013 | error | first section of the course or a chapter is admin/syllabus text | R6 |
| BP-014 | error | judged exercise or problem in a starter | R18 |
| BP-015 | warning | more than one chatbot or interactive per chapter | |
| BP-016 | warning | project lesson with < 3 checkable steps | R13 |
| BP-017 | warning | concept taught but never assessed | |
| BP-018 | error (leads_to not a known course) / warning (no nudges) | next course and nudges | R16 |
| BP-019 | error | concept id not in `concepts` | |
| BP-020 | warning | lessons per chapter differ from spec.structure | |
| BP-021 | warning | a spec input with `use: embed` is not the `media.source` of any step | |
| BP-022 | error | `media.source` is not a spec input with `use: embed` | |
| BP-023 | warning | `media.type: audio` in a lesson (embed form unconfirmed, mcp-gaps x-audio-embed) | R23 |

`lint_ignore: [BP-…]` at the top level silences a rule for this course; record why
in `.jcs/decisions.md`.
