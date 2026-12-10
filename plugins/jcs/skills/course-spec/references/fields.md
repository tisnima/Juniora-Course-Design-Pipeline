# spec.yaml fields

Keys are English; values may be Persian. "R#" refers to skill `retention-playbook`.

## meta
| field | type | allowed / rule |
|---|---|---|
| mode | enum | `new` \| `revise` |
| title | str | Persian title shown on the site |
| slug | str | `^[a-z0-9]+(-[a-z0-9]+)*$`, unique in the catalog |
| track_slug | str | a track slug from `knowledge/catalog.snapshot.json` |
| level | int | `0` = starter, `1+` = level |
| role | enum | `starter` \| `main` \| `side` |
| languages | list | must contain `fa` |
| owner | str | the responsible author |
| deadline | date | `YYYY-MM-DD` (Gregorian) |
| tagline | str | optional until publishing: one line under the course title on the site |
| description | str | optional until publishing: 2-3 sentences on the course page (`sync plan` blocks the course record while empty; or link an existing course with `sync link --key course --id N`) |

## audience
`age_min`/`age_max` (6 ≤ min ≤ max ≤ 18), `prior_knowledge` (list),
`prerequisite_courses` (slugs), `channel` (`b2c` | `school` | `iran-digital`),
`device` (`mobile-first` | `desktop-first`), `motivation` (one concrete sentence).

## outcomes
- `abilities`: 3-8 items `{id, text, evidence}`. `text` = «می‌تونه + observable verb».
  `evidence` ⊂ {mcq, code_completion, completion, interactive, problem, project,
  web_preview, chatbot}; each evidence type must be allowed in `components.max`.
- `final_project`: one sentence. `out_of_scope`: list.

## structure
`chapters` (int), `lessons_per_chapter` (list, length = chapters),
`minutes_per_lesson` (10-15, R15), `microlearning` (must be true, R3),
`max_subsections_per_section` (≤ 8, R2), `certificate_rule` (`complete-100`), `pilot`
(list of lessons the human wants built first for the sample gate, as text or `c01/l03`; `[]` =
the course-architect chooses).

## narrative_engagement
`theme`, `character` (`auto` or an id from `knowledge/characters.yaml` of the same
track), `narrator` (`hoosha`), `learner_role`, `first_lesson_hook` (something visible
in the first 2 minutes, R4), `conversion.target_course_slug` + `conversion.cta`
(optional: only when the human wants another course recommended at the end; empty = none).

## pedagogy
`required_concepts`, `misconceptions`, `example_domains`, `allowed_exercise_types`,
`forbidden_exercise_types`, `difficulty_curve` (`gentle` | `linear` | `steep`),
`assessment_policy.mcq_per_lesson` and `.cc_per_lesson` as `[min, max]`.

## components
`max.<type>`: whole-course cap per component type (0 = forbidden). Types:
multi_choice, code_completion, completion, interactive, chatbot, web_preview,
dataset, blockpy, problem, form. Playbook caps: chatbot ≤ 1 and interactive ≤ 1
per chapter. `editor_language` (`python` | `cpp` | `web` | `blockpy` | `none`),
`judge` (`none` | `python_judge` | `quera`; starters: `none`, R18).

## media
`image_style` (`jkit-flat` | `photo` | `diagram-only`), `agent_makes`, `briefs_for`,
`brand_constraints`. (`existing_videos` is retired: list videos under `inputs`.)

## inputs
One entry per file in the workspace `inputs/` folder (everything the human handed over;
guide: `inputs/README.md`). Fields: `file` (path from the workspace root), `kind`
(`image` | `video` | `audio` | `document` | `text` | `spec` | `data` | `code` | `archive` |
`other`; `cli/run.py inputs scan` guesses it), `use` (`embed` = appears in the course,
`reference` = source material only, `ignore`), `about` (one sentence: what it is and what
it is for), `duration_sec` (required for embedded video/audio), optional `placement`
(`c01/l02`) and `url` (already uploaded to J-Box/Aparat). Every file in `inputs/` must be
listed (SPEC-026), even the brief (`use: reference`).

## accuracy_safety
`sources` (for factual claims), `sensitive_topic_rules`, `age_appropriateness`.

## revise (only when mode = revise)
`course_id` (required), `subtype` (`fix` | `restructure` | `extend` |
`microlearning-ize`), `scope` (required), `frozen`, `evidence` (required),
`hypothesis` (required).

## targets (locked before writing; QA compares the course to them ± tolerance)
`steps_total` (starter ≤ 40, R17), `minutes_per_session` `[10, 15]`,
`subsections_per_section` `[4, 8]`, `new_concepts_per_lesson_max`,
`first_try_target` `[0.70, 0.90]` (R7), `problem_avg_attempts_max` (≤ 3, R12),
`tolerance` (default 0.25).

## acceptance
`cc_first_try_min`, `completion_rate_target`, `qa.{blockers, majors, rubric_min}`.

## lint_ignore (optional)
List of rule ids to silence for this course. Every entry needs a line in
`.jcs/decisions.md` saying why.

## Lint rules

| id | severity | rule |
|---|---|---|
| SPEC-001 | error | required field missing |
| SPEC-002 | error | wrong type or value not allowed |
| SPEC-003 | error | slug format |
| SPEC-004 | error | track_slug not in the catalog snapshot |
| SPEC-005 | error | 3-8 outcomes |
| SPEC-006 | error | outcome not measurable (آشنا/بفهمه/بدونه/…) |
| SPEC-007 | warning (error in outcomes) | vague word without a number |
| SPEC-008 | error (starter) / warning | step budget: starter ≤ 40; others ≤ 200 (R17) |
| SPEC-009 | warning | lesson/session length outside 10-15 min (R15) |
| SPEC-010 | warning | section length outside 4-8 steps (R2) |
| SPEC-011 | warning | first-try target outside 70-90% (R7) |
| SPEC-012 | error | judge or problem in a starter (R18) |
| SPEC-013 | error | revise block missing/incomplete in revise mode |
| SPEC-014 | error | placeholder (TODO) left |
| SPEC-015 | error/warning | unknown character / character of another track |
| SPEC-016 | warning | chatbot or interactive cap above 1 per chapter |
| SPEC-017 | error | deadline not YYYY-MM-DD |
| SPEC-018 | error | age range invalid |
| SPEC-019 | error | outcome evidence uses a component capped at 0 |
| SPEC-020 | warning | `conversion.target_course_slug` is not a course in the catalog |
| SPEC-021 | error | lessons_per_chapter length ≠ chapters |
| SPEC-022 | error | microlearning off (R3) |
| SPEC-023 | error | range is not `[min, max]` with min ≤ max |
| SPEC-024 | error | inputs entry malformed (file/kind/use/about; duration_sec for embedded video/audio) |
| SPEC-025 | error | inputs file does not exist and has no url |
| SPEC-026 | warning | a file in inputs/ is not listed in `inputs` |
| SPEC-027 | warning | `media.existing_videos` used; move to `inputs` |
| SPEC-028 | warning | embedded video longer than 180 s (R5) |
