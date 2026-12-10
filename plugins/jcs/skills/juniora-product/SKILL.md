---
name: juniora-product
description: >
  Product knowledge about Juniora (جونیورا), the Iranian microlearning platform
  for kids and teens: tracks (مسیر) and their levels and starters, audiences and
  roles, track characters and the narrator Hoosha, the content data model
  (Track → Course → Assignment → AssignmentItem → Section → Subsection),
  lesson vs exercise items, and where churn evidence lives. Use whenever a task
  needs to know which track/course something belongs to, whether a course
  already covers a topic, who the learner is, or how content is structured on
  the site; and before writing a spec or blueprint.
---

# Juniora product knowledge

## What Juniora is
A Persian-language learning platform for ages ~9-16. Content is **microlearning**:
short pages (sections) made of steps (subsections) with embedded questions; the
learner must answer a question correctly to move on. Mobile-first (design
breakpoint 360×772). Narration is friendly spoken Persian (محاورهٔ مؤدبانه).

Audiences / roles: `student` (B2C, main audience), `teacher`, `school`, `parent`.
Channels: B2C, schools, and the «ایران دیجیتال» government programme (track 14 for
teachers). Tracks have `available_for_role` flags; most live tracks are student-only.

## Live tracks (is_visible, student)
| id | slug | نام | character | levels on site |
|---|---|---|---|---|
| 1 | code-up | کدآپ (Python) | Python (two snakes) | starter (37) + 1-6 |
| 2 | block-up | بلوک‌آپ (blocks) | Blocky (pixel dino) | starter (22) + 1-2 |
| 7 | code-plus | کدپلاس (C++) | JB (cloud) | starter (192) + 1-3, 5 |
| 9 | ai | کدبات (AI) | CodeBot (robot) | starter (72) + 1-6, ai-automation |
| 10 | web | وب‌آپ | Web | starter (143) + 1-8 |
| 16 | product-design | طراحی محصول | PD | starter (199) + 1-5 |
| 18 | hack-1 | هک و امنیت | hooded figure (not in J-Kit yet) | starter (201) + 1-6 |
| 19 | Financial-Literacy | سواد مالی | Finance (wallet) | starter (200) + 1-4 |

Hidden but useful: **22 `agent-playground`**: where courses built with the jcs agents
are tried; every course in it stays disabled (admins still see it; Metabase counts it).
**8 `playground` (زمین بازی)**: older test courses and CodeBattle. 13 `code-up-micro`: earlier micro version of Python.
17 `quera`: archived imports. Full list with ids, slugs and enabled flags:
`knowledge/catalog.snapshot.json` (refresh: `cli/run.py catalog refresh`).

Before proposing a new course, search the catalog for overlap (same track,
same level, similar title). Name a course it leads to only if the human asked for one.

## Characters and narrator
`knowledge/characters.yaml` maps every track to its character, its Figma name and
the local SVG. **Hoosha (هوشا) is the narrator** of web previews and asides; a
track character appears only as a guest on its own track. Hack-track character is
white-hat: curious and protective, never scary in the text.

## Content model (read the resource before writing)
```
Track (مسیر) → Course (دوره / سطح) → Assignment (فصل) → AssignmentItem (درس یا تمرین)
   → AssignmentItemSection (صفحه / بخش) → AssignmentItemSubsection (زیربخش)
```
- An AssignmentItem is an **exercise** when `itemable_type = problem` (judged), else a
  **lesson**. `icon`: `b-book` lesson, `b-command` exercise, `b-project` project,
  `b-video` video. `has_editor` shows a code editor in a lesson.
- Components (MCQ, code completion, completion, interactive, dataset, chatbot,
  blockpy, form, web preview) are separate records embedded in subsection Markdown
  with `%<type>_<slug>%` tokens. See skill `juniora-mcp-guide`.
- Model references: `knowledge/mcp-resources/04..19-*.md`. Style guide: `01-…`.
  Component catalog: `02-…` (its MCQ `answers` example is wrong; see mcp-gaps #4).

Glossary used in analytics: «شروع دوره» = first step completed; «اتمام دوره» =
all steps completed (certificate rule is 100%). Churn = 30+ days without progress.

## Where the evidence lives
- Metabase DB 8 (ClickHouse; add `FINAL` to tables). DB 2 (MySQL) is unreachable.
- Dashboard **155** "Course Engagement & Churn — root causes" and **161**
  "1st Course Stats": the basis of skill `retention-playbook`.
- Real course dumps written with the MCP: `VScode/Juniora Courses/<course>/`
  (Code-up-starter, Hack-1, Git, Code-plus-starter, …). Read one before writing a
  similar course.

## Design system
J-Kit (Figma `uHlbUN4rei1NwpaOiH2iTK`): font DanaFaNum (fa) / Nunito (en), brand
green `#a0e747`, text on green buttons is dark `#333333`. Lesson UI and the Web
Preview frame: Figma «Courses» (`pefoVgbsgPOQdMDgq2GKxB`). Details: skill
`juniora-design-system` (from M3) and `knowledge/design-system/`.
