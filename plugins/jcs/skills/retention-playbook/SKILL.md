---
name: retention-playbook
description: >
  Juniora's anti-churn rules R1-R23, each grounded in Metabase dashboards 155
  (Course Engagement & Churn, ~133k mid-course churns) and 161 (level-1 stats
  of 8 tracks): where learners quit (section starts, first 10%, video, classic
  pages), why they quit at questions (stuck, not wrong), problem/project stalls,
  and habit (second study day). Use when designing a blueprint, writing or
  reviewing lessons, judging a question's difficulty, scoring churn risk, or
  explaining why a course loses learners.
---

# Retention playbook

Evidence: `references/evidence.md` (numbers + Metabase card ids, read 2026-11-29).
Churn = 30+ days without progress. Level-1 samples are small (19-56 learners per
track), so rules that rest only on dashboard 161 give direction, not exact numbers.
Correlation is not causation; the dashboard itself shows component coverage has no
clear link to completion.

"Check" says who enforces the rule: `BP-xxx` = `jcs blueprint lint`, `SPEC-xxx` =
`jcs spec lint`, a critic name = reviewer agent (M4), `analytics` = post-launch watch.

## A. Where learners quit

| id | rule | evidence | check |
|---|---|---|---|
| R1 | Every section **ends with a hook** to the next (preview or open question) and **starts with action or an image**, never dry text. | 43.5% of churn happens at a section start; 0.25% inside text | BP-011, engagement critic |
| R2 | Sections of **4-8 steps**. Fewer, longer sections = fewer boundaries. No separate 3-step «محک» section. | start-of-section loss: 1-3 steps 3.3%, 4-6 1.5%, 7-10 0.5% | BP-003, SPEC-010 |
| R3 | Always microlearning; classic lesson pages only for reference material. | classic page 10.6% vs 0.25-2% | SPEC-022 |
| R4 | **Safe zone = first 10% of steps**: no problem, no long video, no external game, no admin text. Only quick wins and a strong hook. | main courses lose 48% by 10%, starters 22% | BP-009 |
| R5 | Video ≤ 90 s in the first 10%, ≤ 180 s elsewhere; never at a section start; followed by an interaction. External games get a one-line intro and a clear goal. | video in section 3.9%; AI-for-Oceans at section start 6.4% (starter 18.6%); ai-1 video at section start 24.5% | BP-010 |
| R6 | Never open a course or chapter with a syllabus, formal goals or an intro text. Goals are one sentence: «تو این درس می‌سازی…». | «هدف کلی» 22%, «سرفصل‌ها» 46% (Iran Digital) | BP-013 |

## B. Questions and gates

| id | rule | evidence | check |
|---|---|---|---|
| R7 | Target **first-try 70-90%** per question. No dead ends: wrong-answer feedback shows the way out for each common mistake. | wrong-then-right <0.1% churn; never-right blocks 78% (CC), 49% (MCQ) | SPEC-011, learner-simulator |
| R8 | Reject a code-completion question predicted < 50% first-try. | first-try band 10-20% → 26% blocked; 30-40% → 12%; > 40% → 1-2% | cc-breaker |
| R9 | Completion (typed answer) only for short, unique answers. Regex tested with ≥ 10 positive samples (spaces, Persian/Latin digits, Arabic ی/ک, ZWNJ, case, with/without «ال»). Otherwise use MCQ. | ~46% never typed an accepted answer; `6ddbieiv` 68% never right | regex-breaker |
| R10 | The question itself must not scare: short stem, fully visible on a 360 px screen with its choices, asks exactly what was just taught. | most gate churn leaves without answering: MCQ 11.6k vs 3.4k wrong | mcq-breaker, language critic |
| R11 | After launch, any step with ≥ 30% quit (or 100%) is flagged as a probable bug. | interactive «چاپلوس ۱»: 713 arrived, 713 quit | analytics |

## C. Problems and projects

| id | rule | evidence | check |
|---|---|---|---|
| R12 | Every problem has stepped hints; after 2-3 failed attempts show a walkthrough. Target average attempts ≤ 3. | problem steps lose 4.8%; 44% of quitters there had only wrong answers; ai-1 5.8, block-up-1 9.2, web-2 15.4 attempts | SPEC targets, pedagogy critic |
| R13 | Final project = 3-5 small checkable steps with a ready template; a hard project never blocks the certificate. | level 1 stalls: block-up «کارگاه نقاشی» 67%, web final 20%, finance final 17% | BP-016 |
| R14 | Error/debugging lessons come after a sure win, framed as detective work on an error the learner has already seen. | code-up L1 «ایراد حین اجرا» 15.8%; code-plus «چاپ کردن» 30% | pedagogy critic |

## D. Habit and return

| id | rule | evidence | check |
|---|---|---|---|
| R15 | Design in **session units**: one lesson = one 10-15 min session with one finished result, ending with a **next-lesson hook** («درس بعد ربات‌ت حرف می‌زنه»). Courses are self-paced: the hook must pull the learner on right away AND bring them back another day; never write «فردا». | main: 1 study day → 1.9% finish, 2 → 13%, 4-7 → 43%; starter: 1 → 48%, 2 → 78%; ~60% study only one day | BP-005, BP-011 |
| R16 | Blueprint proposes nudge copy for days 1-3 (Bale, SMS, push) for the product team. | comeback after 1 idle day 41%, after 7 days 20% | BP-018 |
| R17 | Step budget: starter ≤ 40 steps; main level 120-200; more → split the level. | starters with 19-40 steps 42-66% finish; code-up-starter (64) 38%; mains > 150 usually < 25% | SPEC-008, BP-004 |

## E. From our own courses

| id | rule | check |
|---|---|---|
| R18 | No broken code shown on purpose and no judged exercises in a starter (old code-up starter lost 43% and 45% there). | SPEC-012, BP-014 |
| R19 | Teach every syntax rule before testing it (quotes, hyphen, `print`). Blanks must not be swappable. | BP-007, cc-breaker |
| R20 | MCQ: one correct answer, no trick edge cases; correct positions balanced across the course. | comp-multi-choice, mcq-breaker |
| R21 | Narrative arc: the learner is the maker; each lesson ends with an open problem; the last lesson closes the arc (combined project, «چی می‌خوای بسازی؟»); it recommends another course only when the spec names one (house rule 2026-11-30). | SPEC-020, BP-018 |
| R22 | Traceability: every question assesses only what was taught earlier in the same lesson or before; theory never repeats the question's exact example. | BP-006, BP-007 |
| R23 | Components short and mobile-sized; audio only from the main button. | web-preview tests (M3) |

## Churn-risk score (QA, per step)

Start from the observed loss rate of the step type and multiply:
problem ×4.8, video ×3.9, section start ×2.2, classic page ×10.6, text step ×0.25-1;
×2 inside the first 10%; ×(1 + 2·max(0, 0.5 − predicted first-try)) for questions;
×1.5 for sections shorter than 4 steps. The weights are a starting point and are
re-fitted after launch by comparing predictions with cards 2914/2917/2920 filtered
to the course (M5). Report the top 10 risky steps at each gate.
