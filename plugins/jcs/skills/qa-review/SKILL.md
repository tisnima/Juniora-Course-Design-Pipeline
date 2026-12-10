---
name: qa-review
description: >
  The generator/critic (GAN-like) review loop of Juniora Course Studio: which
  critics review a lesson (pedagogy, language, accuracy, engagement,
  learner-simulator with K-12 personas, cc-breaker, question-breaker), the
  checklist ids they cite (knowledge/qa-checklists.yaml), the exact YAML files
  they write under reviews/, how the writer answers each issue (fixed or
  rejected), how the qa-arbiter rules, and the stop rule (PASS / NEXT_ROUND /
  ESCALATE after 3 rounds) computed by `jcs review status`. Use at the review
  and course-qa stages, for /jcs:qa, when running or acting as any critic, or
  when answering critic issues as the writer.
---

# The review loop

Checklists: `knowledge/qa-checklists.yaml` (ids PED, LANG, ACC, ENG, SIM, CCB, QB; each
with a default severity). Personas: `references/personas/` (young-learner 9-11,
teen-learner 12-16, absolute-beginner, parent, teacher). Machine checks (`jcs lint`,
`jcs test`) are the final word wherever a rule is mechanical; critics never repeat them.

## One round for one lesson
CLI = `python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" … --path <ws>`
1. `CLI review new-round <c01/l02>` creates `reviews/c01-l02/rN/` and prints the critics
   to run (the five reviewers, plus `cc-breaker` if the lesson has code-completion, plus
   `question-breaker` if it has MCQ or completion).
2. **Critics in parallel, blind**: each gets only the workspace path, lesson key and round.
   A critic reads the lesson files, `spec.yaml`, `blueprint.yaml` (this lesson and earlier
   ones), `knowledge/house-rules.md`, `.jcs/decisions.md` (course rules), the checklist,
   and earlier lessons when it needs them. It never reads other critics' files, the
   writer's responses, or earlier rounds (no anchoring).
3. Each critic writes `reviews/c01-l02/rN/<critic>.yaml` (format below) and nothing else.
4. `CLI review status --lesson c01/l02` → `NEEDS_RESPONSES`: the **writer** (lesson-writer for
   text, component-builder for components) fixes the lesson and writes
   `responses.yaml`, one entry per issue (minor ones too, ideally).
5. Rejected issues → `NEEDS_ARBITER`: `qa-arbiter` writes `arbiter.yaml`
   (uphold → the writer must fix it; dismiss → closed).
6. `CLI test` + `CLI lint --lesson`, then `CLI review status` again:
   - `PASS`: the latest round raised no blocker/major (except dismissed ones), every rubric
     score ≥ `acceptance.qa.rubric_min` (default 4), lint/test have no errors.
   - `NEXT_ROUND`: run step 1 again (fresh critic contexts).
   - `ESCALATE`: 3 rounds without PASS. Stop; the open issues go to the human at the
     next gate. Never loop further.

## Critic file (`<critic>.yaml`)
```yaml
critic: pedagogy            # pedagogy | language | accuracy | engagement | learner | cc-breaker | question-breaker
lesson: c01/l02
round: 1
scores: {alignment: 4, sequencing: 3, cognitive_load: 4}   # the critic's rubric, integers 1-5
issues:
  - id: p1                  # unique inside this file
    checklist: PED-01
    severity: blocker       # blocker | major | minor (default from the checklist; lower with a reason)
    where: content/c01/l02/s2-03.md:7      # file:line, or file:component-slug
    evidence: "the MCQ asks about `input()`, first taught in c01/l03"
    suggestion: "ask about print() instead, or move the question to l03"
note: ""                    # required when issues is empty: what you checked and why nothing is wrong
```
The learner-simulator adds per persona:
`personas: [{persona: young-learner, quit_at: "s2-04", reason: "…", minutes: 14,
first_try: {cc-l2-print: 0.55, q-l2-quotes: 0.8}}]`.

Rules for every critic:
- **Find at least one real issue, or write a `note`** saying what you checked and why there
  is no blocker with this evidence. Praise is not an issue.
- One issue = one problem at one place, with evidence a human can verify in 30 seconds.
- Found a problem? **Search the whole lesson (and earlier lessons) for the same class** and
  report each instance.
- Use the checklist of your own critic only; cite the exact id.

## Writer responses (`responses.yaml`)
```yaml
round: 1
responses:
  - {issue: pedagogy/p1, action: fixed, note: "question now asks about print()"}
  - {issue: language/l3, action: rejected, note: "«آرایه‌ست» is the spoken form; house rule"}
```
Fix in the lesson files, then answer. A rejection needs a concrete reason (rule, house
rule, spec). Do not edit critic files.

## Arbiter (`arbiter.yaml`)
```yaml
round: 1
rulings:
  - {issue: language/l3, ruling: dismiss, note: "house rule 2026-11-30 allows spoken contractions"}
```
The arbiter reads the issue, the response, the cited rule and the lesson. Machine results
and house rules beat opinions; when in doubt about a learner's experience, uphold.

## Course QA (stage course-qa)
`CLI lint` (no `--lesson`: adds course checks LX-001…003) and `CLI test`, then
`CLI report qa` → `reports/qa.md`: lint/test totals, every lesson's review verdict and open
issues, predicted first-try below 50 % (R8), the churn-risk top 10. ESCALATE lessons and
open blockers are listed first; they go to the human at the publish gate.

## Keeping critics honest (calibration, M5)
`CLI calibrate plant` copies a lesson and plants known errors; critics review the copy;
`CLI calibrate score` measures recall. A critic below 80 % recall gets its agent prompt or
checklist sharpened before the next course.
