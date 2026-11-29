# Assignment Item Multi Choice Questions Table Documentation

## Description

`Assignment Item Multi Choice Questions` represent multiple-choice questions embedded within lesson content.

**Actual table name in database:** `assignment_item_multi_choice_questions`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `assignment_item_multi_choice_questionables` (`assignment_item_multi_choice_questionable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this question is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `assignment_item_multi_choice_questionables` (type = `assignment_item_subsection`) | The microlearning subsections where this question is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the question |
| `slug` | - | `String` | String identifier used in question URLs |
| `title` | Field containing JSON | `Nullable(String)` | Question statement/title |
| `description` | Description | `String` | Explanation or description related to the answer |
| `correct_answer_text` | - | `Nullable(String)` | Text displayed when the answer is correct |
| `wrong_answer_text` | Category | `Nullable(String)` | Text displayed when the answer is incorrect |
| `data` | Field containing JSON | `String` | Content and options of the multiple-choice question |
| `force_ltr_choices` | - | `Bool` | Indicates whether all options should be displayed left-to-right |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question last update timestamp |

---

# Assignment Item Multi Choice Questionables Table Documentation

## Description

`Assignment Item Multi Choice Questionables` stores the relationships between multiple-choice questions and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `AssignmentItemMultiChoiceQuestion` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `assignment_item_multi_choice_questionables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemMultiChoiceQuestion` | belongsTo | `AssignmentItemMultiChoiceQuestion` | `assignment_item_multi_choice_questionables.assignment_item_multi_choice_question_id` → `assignment_item_multi_choice_questions.id` | The multi-choice question referenced by this pivot record. |
| `assignmentItemMultiChoiceQuestionable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `assignment_item_multi_choice_questionables.assignment_item_multi_choice_questionable_type` + `assignment_item_multi_choice_questionables.assignment_item_multi_choice_questionable_id` | The learning content item the question is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `assignment_item_multi_choice_question_id` | Foreign Key | `UInt64` | Identifier of the related multiple-choice question |
| `assignment_item_multi_choice_questionable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `assignment_item_multi_choice_questionable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

