---
name: course-design
description: >
  Design the blueprint of a Juniora course from its spec: chapters, one-session
  lessons, 4-8-step sections, concept order, where each question goes, the
  outcome→assessment traceability matrix, difficulty curve, narrative arc,
  media plan, closing lesson and nudges, written as blueprint.yaml and
  checked by `jcs blueprint lint`. Use at pipeline stages product-fit and
  blueprint, when restructuring a course, or when asked how a course or
  lesson should be organised.
---

# Course design (blueprint)

Input: a lint-clean `spec.yaml`. Output: `blueprint.yaml` that passes
`python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" blueprint lint blueprint.yaml`
with zero errors, rendered to `blueprint.md` for the plan gate. Format and rule list:
`references/blueprint-format.md`. Retention rules (R#): skill `retention-playbook`.

## 1. Product fit (stage product-fit)
1. From `knowledge/catalog.snapshot.json`, list courses in the same track; open the
   nearest one (`get-course-relations-tool`, read only) to see what it teaches.
2. Write `fit.position`, `fit.overlaps` (what is shared and why this course is still
   needed), `fit.prerequisites`, and day 1-3 `fit.nudges`. `fit.leads_to` only if spec
   `conversion.target_course_slug` names a course: by default no course is recommended.

## 2. Concepts first
List every concept the outcomes need, as short ids with a Persian name, in the order
they will be taught. Respect prerequisites: a concept appears only after the ones it
uses. ≤ `targets.new_concepts_per_lesson_max` new concepts per lesson (cognitive load).

## 3. Lessons = sessions
- One lesson = one 10-15 minute session with one finished, visible result. Its `goal`
  says what the learner builds («تو این درس می‌سازی…»), never what they will «learn».
- End every lesson but the last with a `next_hook` that teases the next lesson's result
  («درس بعد ربات‌ت حرف می‌زنه»). Courses are self-paced: the learner may continue right
  away or come back days later, so the hook works for both and never says «فردا».
- Lesson 1 starts with action and produces something within 2 minutes (R4). No
  syllabus, goals list or course intro anywhere at a start (R6).
- Order inside a lesson: hook → worked example → guided practice (CC with few blanks)
  → independent check (MCQ / CC with more blanks) → open problem that leads on (R21).
- Errors and debugging come after a sure win, as detective work (R14).
- The last lesson closes the arc: combined mini-project and a «چی می‌خوای بسازی؟»
  interactive (R21). It points to another course (paid levels, CTA) only when the spec
  names one; by default it recommends nothing.

## 4. Sections and steps
- 4-8 steps per section (R2). Prefer fewer, longer sections; fold assessment into
  them instead of a separate 3-step «محک» section.
- Each section opens with `action`, `image` or `question` and (except the lesson's last)
  closes with a `closer_hook` (R1).
- One step = one subsection on the site: a short idea, an example, at most one
  component as its last element.
- The first 10% of all steps is the safe zone: no problem, no external game, video
  ≤ 90 s (R4, R5). No video opens a section; follow a video with an interaction.

## 5. Questions and traceability
- Every question lists `assesses` (concept ids) and `outcome` (spec id). A question
  may only assess concepts taught at or before its step (R19, R22).
- Every spec outcome is assessed at least once; every taught concept is assessed at
  least once (BP-006, BP-017).
- Mix: early in a lesson MCQ/CC with 1-2 blanks; later CC with more blanks.
  Completion (typed answer) only for short unique answers (R9).
- Respect `spec.components.max` and ≤ 1 chatbot and ≤ 1 interactive per chapter.
- Slugs: `<course-prefix>-<lesson>-<what>`, lowercase, unique, stable forever (revise
  mode keeps them).

## 6. Media plan
Mark each step that needs media: `svg`/`diagram` (the agent draws them), `illustration`
or `video` (brief for a human). Track character only on its own track; the narrator
is Hoosha (`knowledge/characters.yaml`).

## 7. Before the plan gate
Run lint until no errors; fix warnings or justify each in `.jcs/decisions.md`. Render
`blueprint.md`; it shows the per-lesson table, the outcome→assessment matrix, the
10 riskiest steps by the playbook score, and the nudges.
