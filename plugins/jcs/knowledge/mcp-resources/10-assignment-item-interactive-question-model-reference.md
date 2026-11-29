# Assignment Item Interactive Questions Table Documentation

## Description

`Assignment Item Interactive Questions` represent interactive questions embedded within lesson content.

**Actual table name in database:** `assignment_item_interactive_questions`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `assignment_item_interactive_questionables` (`assignment_item_interactive_questionable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this question is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `assignment_item_interactive_questionables` (type = `assignment_item_subsection`) | The microlearning subsections where this question is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the question |
| `slug` | - | `String` | String identifier used in question URLs |
| `title` | Field containing JSON | `Nullable(String)` | Question text |
| `data` | Field containing JSON | `String` | Question options/content |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Question last update timestamp |

---

# Assignment Item Interactive Questionables Table Documentation

## Description

`Assignment Item Interactive Questionables` stores the relationships between interactive questions and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `AssignmentItemInteractiveQuestion` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `assignment_item_interactive_questionables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemInteractiveQuestion` | belongsTo | `AssignmentItemInteractiveQuestion` | `assignment_item_interactive_questionables.assignment_item_interactive_question_id` → `assignment_item_interactive_questions.id` | The interactive question referenced by this pivot record. |
| `assignmentItemInteractiveQuestionable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `assignment_item_interactive_questionables.assignment_item_interactive_questionable_type` + `assignment_item_interactive_questionables.assignment_item_interactive_questionable_id` | The learning content item the question is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `assignment_item_interactive_question_id` | Foreign Key | `UInt64` | Identifier of the related interactive question |
| `assignment_item_interactive_questionable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `assignment_item_interactive_questionable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

