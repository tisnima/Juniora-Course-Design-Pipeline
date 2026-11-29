# Form Problems Table Documentation

## Description

Each `Form Problem` represents a form-based question or interactive form within the system.

**Actual table name in database:** `form_problems`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `form_problemables` (`form_problemable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this form is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `form_problemables` (`form_problemable_type` = `assignment_item_subsection`) | The microlearning subsections where this form is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the form |
| `slug` | - | `String` | String identifier used in URLs for the form |
| `title` | Title | `Nullable(String)` | Title of the form |
| `description` | Description | `Nullable(String)` | Description of the form |
| `has_submit_successful_page` | - | `Bool` | Indicates whether a dedicated success page is shown after successful submission |
| `submit_successful_page_title` | Title | `Nullable(String)` | Title of the success page shown after submission |
| `submit_successful_page_description` | Description | `Nullable(String)` | Description of the success page shown after submission |
| `has_dedicated_page` | - | `Bool` | Indicates whether the form has a dedicated page |
| `dedicated_page_requires_login` | - | `Bool` | Indicates whether login is required to view the dedicated form page |
| `max_attempts` | - | `UInt32` | Maximum number of times the form can be submitted |
| `max_correct_attempts` | - | `UInt32` | Maximum number of times the form can be submitted correctly |
| `data` | Field containing JSON | `String` | JSON data representing form questions |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Form creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Form last update timestamp |

---

# Form Problemables Table Documentation

## Description

`Form Problemables` stores the relationships between forms and learning content items such as assignment items (lessons/exercises) and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `FormProblem` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `form_problemables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `formProblem` | belongsTo | `FormProblem` | `form_problemables.form_problem_id` → `form_problems.id` | The form referenced by this pivot record. |
| `formProblemable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `form_problemables.form_problemable_type` + `form_problemables.form_problemable_id` | The learning content item the form is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `form_problem_id` | Foreign Key | `UInt64` | Identifier of the related form |
| `form_problemable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `form_problemable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

