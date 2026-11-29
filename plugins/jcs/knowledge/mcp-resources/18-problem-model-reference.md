# Problems Table Documentation

## Description

`Problems` represent different types of questions, including coding problems, block-based problems, and ML playground tasks.

**Actual table name in database:** `problems`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItem` | morphOne | `AssignmentItem` | `assignment_items.itemable_type` = `problem`, `assignment_items.itemable_id` → `problems.id` | The assignment item (exercise) wrapping this problem. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the problem |
| `problem_type` | Category | `Enum8('exercise' = 1, 'project' = 2)` | Type of problem (currently always `exercise`; this column should be removed) |
| `game_type` | Category | `Nullable(Enum8('code' = 1, 'codeturtle' = 2, 'blockpy' = 3, 'bird' = 4, 'movie' = 5, 'maze' = 6, 'turtle' = 7, 'fileupload' = 8, 'mlplayground' = 9, 'chatbot' = 10, 'api' = 11, 'jupyter' = 12))` | Type of interactive environment (block-based, coding, ML playground, etc.) |
| `max_blocks` | - | `UInt8` | Maximum number of blocks allowed (used in block-based problems) |
| `map` | Field containing JSON | `String` | Problem-related structured data |
| `initial_problem` | - | `Nullable(String)` | Initial starter code for the problem |
| `solution_problem_submission_id` | - | `Nullable(UInt64)` | Identifier of the submission that contains the solution |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Problem creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Problem last update timestamp |

