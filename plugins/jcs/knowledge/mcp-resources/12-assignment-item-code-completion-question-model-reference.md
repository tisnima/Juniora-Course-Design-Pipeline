# Assignment Item Code Completion Questions Table Documentation

## Description

`Assignment Item Code Completion Questions` represent code-based fill-in-the-blank questions.

**Actual table name in database:** `assignment_item_code_completion_questions`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `assignment_item_code_completion_questionables` (`assignment_item_code_completion_questionable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this question is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `assignment_item_code_completion_questionables` (type = `assignment_item_subsection`) | The microlearning subsections where this question is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the code completion question |
| `slug` | - | `String` | String identifier of the code completion question |
| `type` | Category | `Enum8('web' = 1, 'python' = 2)` | Type of the question |
| `codes` | Field containing JSON | `String` | Content of the question/code snippets |
| `codes_hash` | - | `String` | Hash of the question content. If changed, previous submissions are considered invalid |
| `extra_buttons` | - | `Nullable(String)` | Additional selectable buttons available in the question |
| `correct_answer_text` | Category | `Nullable(String)` | Text displayed when the answer is correct |
| `wrong_answer_text` | Category | `Nullable(String)` | Text displayed when the answer is incorrect |
| `show_preview` | - | `Bool` | Indicates whether the code should be executed and previewed |
| `show_console_output` | - | `Bool` | If the question type is `web`, specifies whether browser console output should be displayed |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question last update timestamp |

---

# Assignment Item Code Completion Questionables Table Documentation

## Description

`Assignment Item Code Completion Questionables` stores the relationships between code completion questions and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `AssignmentItemCodeCompletionQuestion` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `assignment_item_code_completion_questionables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemCodeCompletionQuestion` | belongsTo | `AssignmentItemCodeCompletionQuestion` | `assignment_item_code_completion_questionables.assignment_item_code_completion_question_id` → `assignment_item_code_completion_questions.id` | The code completion question referenced by this pivot record. |
| `assignmentItemCodeCompletionQuestionable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `assignment_item_code_completion_questionables.assignment_item_code_completion_questionable_type` + `assignment_item_code_completion_questionables.assignment_item_code_completion_questionable_id` | The learning content item the question is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `assignment_item_code_completion_question_id` | Foreign Key | `UInt64` | Identifier of the related code completion question |
| `assignment_item_code_completion_questionable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `assignment_item_code_completion_questionable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

