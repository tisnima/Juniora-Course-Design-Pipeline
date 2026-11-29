# Assignments Table Documentation

## Description

`Assignments` represent the chapters or sections of courses.

**Actual table name in database:** `assignments`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentable` | morphTo | `Course` \| `CodeBattle` | `assignments.assignmentable_type` + `assignments.assignmentable_id` | The parent model (a `Course` or a `CodeBattle`) that owns this assignment. |
| `assignmentItems` | hasMany | `AssignmentItem` | `assignment_items.assignment_id` → `assignments.id` | The lessons/exercises that belong to this assignment. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the assignment/chapter |
| `title` | Field containing JSON | `String` | Assignment/chapter title |
| `order` | - | `UInt32` | Display order |
| `min_percent_to_get_score` | Score | `UInt8` | Minimum required percentage (0–100) for the assignment to be considered completed |
| `is_enabled` | - | `Bool` | Indicates whether the assignment is visible to regular users |
| `is_public` | - | `Bool` | This field is no longer used and should be removed |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Assignment creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Assignment last update timestamp |
| `assignmentable_type` | Category | `String` | Type of model the assignment belongs to. Currently, the value is either `course` or `code_battle` |
| `assignmentable_id` | - | `UInt64` | Identifier of the model the assignment belongs to |

