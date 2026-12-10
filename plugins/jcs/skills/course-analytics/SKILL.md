---
name: course-analytics
description: >
  Real learner data for one Juniora course from Metabase dashboard 155 (ClickHouse, DB
  8): card 2920 top churn points, 2917 blocker questions, 2921 course funnel, all
  filtered by the course slug; how to run them through the Metabase MCP, import them
  (`jcs analytics import`) and read reports/analytics.md (R11 probable bugs, R8 hard
  questions, R9 strict regexes, prediction vs reality). Use for /jcs:analyze, the audit
  of /jcs:revise, the retro, or any question about how learners did in a course.
---

# Course analytics

Glossary first: `glossary()` of the Metabase MCP (definitions of started, completed,
churned override your reading). Churned = no progress anywhere for 30+ days.

Courses in track `agent-playground` (id 22) are disabled trials: their rows are admin and
test views, not learners. Never use them as evidence or mix them into track numbers.

## Pull (analyst agent)
For each card run `run_saved_question` with `parameters: [{id: "course", value: "<slug>"}]`
and `row_limit: 2000`, then save the result verbatim and import it:
| card | what | key columns |
|---|---|---|
| 2920 | top churn points | item, section, subsection, step_type, position, course_progress_pct, learners_arrived, learners_quit_here, quit_pct |
| 2917 | blocker questions | question_type, question_slug, learners, first_try_right_pct, never_right_pct, blocked_pct, avg_tries_when_never_right |
| 2921 | funnel started → 25/50/75 % → completed | per course row |
`python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" analytics import --card 2920 <file> --path <ws>`
(same for 2917 and 2921), then `analytics report --path <ws>`.
If a result says `truncated: true`, raise row_limit (max 2000) or note it.

## Read
- Rows are matched to local keys: churn points by subsection title (+ section title),
  questions by slug. Unmatched rows are titles not in blueprint.yaml (renamed on the site?).
- **R11**: a step losing ≥ 30 % of the learners who reach it is a probable bug (broken
  component, wrong answer key, missing button), not just hard content. Open it first.
- **R8**: first-try < 50 %: rewrite the question or teach the missing piece before it.
- **R9**: a completion question with never-right ≥ 30 % usually has a regex that rejects
  valid answers (digits, spaces, ی/ي).
- Low avg tries when never right (≈1) = learners quit after one wrong answer: the
  feedback text is the problem. High avg tries = genuinely too hard.
- Prediction vs reality: the Spearman correlation of the blueprint churn risk with the real
  quit %, and the mean error of the learner-simulator's first-try. Both feed the retro.
Small samples (< 30 learners on a step) are direction, not proof: say so.
