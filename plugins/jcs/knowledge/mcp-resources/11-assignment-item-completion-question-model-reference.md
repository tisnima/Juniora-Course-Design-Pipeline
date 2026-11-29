# Assignment Item Completion Questions Table Documentation

## Description

`Assignment Item Completion Questions` represent fill-in-the-blank style questions.

**Actual table name in database:** `assignment_item_completion_questions`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `assignment_item_completion_questionables` (`assignment_item_completion_questionable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this question is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `assignment_item_completion_questionables` (type = `assignment_item_subsection`) | The microlearning subsections where this question is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the question |
| `slug` | - | `String` | String identifier used in question URLs |
| `title` | Title | `Nullable(String)` | Question statement/title |
| `content` | Category | `Nullable(String)` | Content displayed between the blanks |
| `description` | Description | `String` | Description or explanation related to the question answer |
| `correct_answer_text` | Category | `Nullable(String)` | Text displayed when the answer is correct |
| `wrong_answer_text` | Category | `Nullable(String)` | Text displayed when the answer is incorrect |
| `first_answer_regex` | - | `Nullable(String)` | Regular expression used to validate the first blank answer |
| `second_answer_regex` | Category | `Nullable(String)` | Regular expression used to validate the second blank answer |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question last update timestamp |

---

# Assignment Item Completion Questionables Table Documentation

## Description

`Assignment Item Completion Questionables` stores the relationships between fill-in-the-blank questions and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `AssignmentItemCompletionQuestion` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `assignment_item_completion_questionables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemCompletionQuestion` | belongsTo | `AssignmentItemCompletionQuestion` | `assignment_item_completion_questionables.assignment_item_completion_question_id` → `assignment_item_completion_questions.id` | The fill-in-the-blank question referenced by this pivot record. |
| `assignmentItemCompletionQuestionable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `assignment_item_completion_questionables.assignment_item_completion_questionable_type` + `assignment_item_completion_questionables.assignment_item_completion_questionable_id` | The learning content item the question is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `assignment_item_completion_question_id` | Foreign Key | `UInt64` | Identifier of the related fill-in-the-blank question |
| `assignment_item_completion_questionable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `assignment_item_completion_questionable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

