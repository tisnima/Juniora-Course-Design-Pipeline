# Microlearning Component Catalog

Each subsection (`AssignmentItemSubsection`) of a microlearning lesson can embed interactive components. Below: every component, its embed syntax, when to use it, and authoring rules.

## Embedding syntax

To embed a component inside subsection content, drop the embed token on its own line with a blank line before and after:

```
متن قبل از کامپوننت.

%component_type_<slug>%

متن بعد از کامپوننت.
```

Replace `<slug>` with the component's slug. The platform replaces the token with the rendered component.

---

## 1. Form Problem (سوال فرمی) — `%form_<slug>%`

Standalone form with multiple-choice, short-answer, long-answer, or file-upload questions.

**Model key:** `form_problem`. Use `CreateFormProblemTool` to author.

**When to use:** general feedback or assessments at the end of a section. Less common in microlearning than the dedicated components below.

**Embed:** `%form_<slug>%`

---

## 2. Multi-Choice Question (سوال چندگزینه‌ای) — `%multi_choice_question_<slug>%`

Single- or multi-answer multiple-choice question with an explanation flip-card.

**Model key:** `assignment_item_multi_choice_question`. Use `CreateAssignmentItemMultiChoiceQuestionTool`.

**Data JSON shape:**
```json
{ "is_multi": true, "choices": ["A", "B", "C", "D"], "answers": [0] }
```

**Rules:**

- Must be the LAST element of its subsection — user must answer correctly to advance.
- The `description` field is the explanation; leave it empty if there's nothing useful to show, otherwise the flip-card flashes a single line and looks unfinished.
- `force_ltr_choices: true` when choices are code/identifiers that should render LTR.

**Embed:** `%multi_choice_question_<slug>%`

---

## 3. Interactive Question (سوال تعاملی) — `%interactive_question_<slug>%`

Opinion/exploration question with per-choice feedback. No right/wrong; every choice shows tailored text.

**Model key:** `assignment_item_interactive_question`. Use `CreateAssignmentItemInteractiveQuestionTool`.

**Data JSON shape:**
```json
{ "choices": ["A", "B", "C", "D"], "contents": ["text after A", "text after B", "text after C", "text after D"] }
```

**When to use:** ice-breakers, scenario discussions, "what do you think happened?" prompts.

**Embed:** `%interactive_question_<slug>%`

---

## 4. Completion Question (سوال تکمیل‌کردنی) — `%completion_question_<slug>%`

Fill-in-the-blank short-answer question validated via regex.

**Model key:** `assignment_item_completion_question`. Use `CreateAssignmentItemCompletionQuestionTool`.

**Rules:**

- Answer must be unique enough that a regex can validate all reasonable user inputs.
- `first_answer_regex` validates blank 1; `second_answer_regex` for blank 2 (optional).
- Sample regex for "44" allowing Persian or English digits: `^\s*(۴|4)(۴|4)\s*$`

**Embed:** `%completion_question_<slug>%`

---

## 5. Code Completion Question (سوال تکمیل‌کردنی کدی) — `%code_completion_question_<slug>%`

Fill blanks in a code snippet. Choices can be visible buttons or hidden (user types).

**Model key:** `assignment_item_code_completion_question`. Use `CreateAssignmentItemCodeCompletionQuestionTool`.

**Fields:**

- `type`: `web` or `python`
- `codes`: JSON-encoded snippet structure
- `extra_buttons`: optional extra clickable tokens to make it harder
- `show_preview` / `show_console_output`: render the code result alongside the question

**Embed:** `%code_completion_question_<slug>%`

---

## 6. Dataset (دیتاست — جدول و نمودار) — `%dataset_<slug>%`

Tabular data with filters, sortable columns, and chart views (bar, line, donut, etc.).

**Model key:** `assignment_item_dataset`. Use `CreateAssignmentItemDatasetTool`.

**Filter syntax in the filterable-columns field:**

- Default (single AND'd filters): `passengers:100,150,200`
- Multi-operator with OR/AND: first line `*`, then per-filter blocks. See docs/Mcp/course-content-guide.md for the exact grammar.

**Custom chart config** (optional JSON, all keys optional):
```json
{
  "markers.size": 5,
  "grid.xaxis.lines.show": "true",
  "colors": ["#A0E747"],
  "forecastDataPoints.count": 10
}
```

Refer to ApexCharts.js docs for the full set of supported keys.

**Embed:** `%dataset_<slug>%`

---

## 7. BlockPy Editor (ادیتور BlockPy) — `%blockpy_<slug>%`

Mid-lesson Python editor that supports both text and block modes (auto-converting between them). Students can run the code and view console output.

**Model key:** `block_py_editor`. Use `CreateBlockPyEditorTool`.

**Embed:** `%blockpy_<slug>%`

---

## 8. Inline Question (سوال inline) — embed via a `Problem` reference

Wraps any `Problem` (ML playground, code exercise, file-upload exercise, etc.) inside a microlearning subsection so students can attempt it without leaving the lesson.

**Model key:** `problem`. Use `CreateProblemTool` to set up the problem first, then link the assignment-item via `itemable_type: "problem"`, `itemable_id: <problem_id>`.

**When to use:** mid-lesson "try it" interludes — exactly the spot where dropping into a separate exercise would break flow.

---

## 9. Chatbot (چت‌بات) — `%chatbot_<slug>%`

LLM-powered assistant with custom model, system prompt, temperature, optional retrieval, and a per-user message cap.

**Model key:** `assignment_item_chatbot`. Use `CreateAssignmentItemChatbotTool`.

**Fields:**

- `model`: LLM identifier
- `instructions`: system prompt (translatable; can be hidden/visible/editable)
- `temperature`: numeric, hidden/visible/editable per the corresponding `show_*`/`is_*_editable` flags
- `has_retrieval` + `retrievals`: enable RAG
- `is_publishable`: allow students to spawn project-chatbots from this template
- `is_public`: expose via URL
- `messages_count_limit`: per-user cap (admins exempt)

**Embed:** `%chatbot_<slug>%`

---

## Authoring rules

1. **Question-style components** (multi-choice, completion, code-completion, interactive) MUST be placed at the END of an `AssignmentItemSubsection`. Users have to answer to advance — putting one mid-subsection breaks the flow.
2. Each component has its OWN slug, unique within its component type. Slugs are case-sensitive and used in embed tokens.
3. Embed tokens (`%...%`) must sit on their own line with a blank line before and after — otherwise the parser won't replace them.
4. **AI for Oceans game levels** are inlinable too via fixed tokens (in order):
   - `%ai_for_oceans_fishvtrash%`
   - `%ai_for_oceans_creaturesvtrashdemo%`
   - `%ai_for_oceans_creaturesvtrash%`
   - `%ai_for_oceans_short%`
   - `%ai_for_oceans_long%`
5. **Arvan/Aparat videos** also have dedicated tokens — see [docs/Mcp/course-content-guide.md](docs/Mcp/course-content-guide.md).

