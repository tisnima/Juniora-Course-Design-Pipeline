# Assignment Item Sections Table Documentation

## Description

`Assignment Item Sections` represent the sections of microlearning lessons.
These sections are displayed in the navbar of microlearning lesson pages.

**Actual table name in database:** `assignment_item_sections`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItem` | belongsTo | `AssignmentItem` | `assignment_item_sections.assignment_item_id` → `assignment_items.id` | The lesson/exercise this section belongs to. |
| `assignmentItemSubsections` | hasMany | `AssignmentItemSubsection` | `assignment_item_subsections.assignment_item_section_id` → `assignment_item_sections.id` | The subsections that belong to this section. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the section |
| `assignment_item_id` | Foreign Key | `UInt64` | Identifier of the related `Assignment Item` that this section belongs to |
| `title` | Field containing JSON | `String` | Section title (used in page titles for users and in the admin panel for administrators) |
| `description` | Field containing JSON | `String` | This field is no longer used and should be removed |
| `order` | - | `UInt32` | Display order of the section |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Section creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Section last update timestamp |

